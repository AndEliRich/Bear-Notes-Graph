#!/usr/bin/env python3
"""
Bear Notes Graph Viewer
Visualize your Bear notes as an interactive graph showing connections via tags and backlinks.
"""

import sqlite3
import os
import re
import json
import http.server
import socketserver
import webbrowser
import threading
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Set, Tuple, Optional
from dataclasses import dataclass, asdict
from urllib.parse import parse_qs, urlparse

# Bear Notes database location on macOS
BEAR_DB_PATH = os.path.expanduser(
    "~/Library/Group Containers/9K33E3U3T4.net.shinyfrog.bear/Application Data/database.sqlite"
)

# Alternative paths for different Bear versions
BEAR_DB_PATHS = [
    os.path.expanduser("~/Library/Group Containers/9K33E3U3T4.net.shinyfrog.bear/Application Data/database.sqlite"),
    os.path.expanduser("~/Library/Containers/net.shinyfrog.bear/Data/Documents/Application Data/database.sqlite"),
]


@dataclass
class Note:
    """Represents a Bear note."""
    id: str
    title: str
    text: str
    tags: List[str]
    backlinks: List[str]  # Titles of notes this note links to
    creation_date: str
    modification_date: str
    is_trashed: bool = False


@dataclass
class GraphNode:
    """Represents a node in the graph."""
    id: str
    title: str
    tags: List[str]
    note_count: int = 1  # For tag nodes, this is the count of notes with this tag
    node_type: str = "note"  # "note" or "tag"


@dataclass
class GraphEdge:
    """Represents an edge in the graph."""
    source: str
    target: str
    edge_type: str  # "tag", "backlink"
    weight: int = 1


class BearNotesReader:
    """Reads notes from the Bear Notes SQLite database."""

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or self._find_database()

    def _find_database(self) -> str:
        """Find the Bear Notes database."""
        for path in BEAR_DB_PATHS:
            if os.path.exists(path):
                return path
        raise FileNotFoundError(
            "Bear Notes database not found. Make sure Bear is installed and has been opened at least once."
        )

    def read_notes(self) -> List[Note]:
        """Read all notes from the database."""
        notes = []

        try:
            conn = sqlite3.connect(f"file:{self.db_path}?mode=ro", uri=True)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # Query to get all notes (not trashed)
            query = """
                SELECT
                    ZUNIQUEIDENTIFIER as id,
                    ZTITLE as title,
                    ZTEXT as text,
                    ZCREATIONDATE as creation_date,
                    ZMODIFICATIONDATE as modification_date,
                    ZTRASHED as is_trashed
                FROM ZSFNOTE
                WHERE ZTRASHED = 0
                ORDER BY ZMODIFICATIONDATE DESC
            """

            cursor.execute(query)
            rows = cursor.fetchall()

            for row in rows:
                text = row['text'] or ''
                title = row['title'] or 'Untitled'

                # Extract tags and backlinks from the note text
                tags = self._extract_tags(text)
                backlinks = self._extract_backlinks(text)

                note = Note(
                    id=row['id'],
                    title=title,
                    text=text,
                    tags=tags,
                    backlinks=backlinks,
                    creation_date=str(row['creation_date']),
                    modification_date=str(row['modification_date']),
                    is_trashed=bool(row['is_trashed'])
                )
                notes.append(note)

            conn.close()

        except sqlite3.Error as e:
            print(f"Database error: {e}")
            raise

        return notes

    def _extract_tags(self, text: str) -> List[str]:
        """Extract Bear tags from note text.

        Bear supports:
        - #tag
        - #multi-word tag#
        - #nested/tag#
        """
        tags = set()

        # Pattern for simple tags: #word (not followed by #)
        simple_pattern = r'#([a-zA-Z0-9_-]+)(?!\S*#)'

        # Pattern for multi-word tags: #multi word tag#
        multiword_pattern = r'#([^#\n]+)#'

        # Find multi-word tags first
        for match in re.finditer(multiword_pattern, text):
            tag = match.group(1).strip()
            if tag:
                tags.add(tag)

        # Remove multi-word tags from text to avoid double-counting
        text_without_multiword = re.sub(multiword_pattern, '', text)

        # Find simple tags
        for match in re.finditer(simple_pattern, text_without_multiword):
            tag = match.group(1).strip()
            if tag and not tag.startswith('!'):  # Ignore image tags
                tags.add(tag)

        return list(tags)

    def _extract_backlinks(self, text: str) -> List[str]:
        """Extract Bear wiki-style backlinks from note text.

        Bear supports [[Note Title]] style links.
        """
        backlinks = []

        # Pattern for wiki-style links: [[Note Title]]
        pattern = r'\[\[([^\]]+)\]\]'

        for match in re.finditer(pattern, text):
            link_text = match.group(1).strip()
            if link_text:
                backlinks.append(link_text)

        return backlinks


class GraphBuilder:
    """Builds a graph from Bear notes."""

    def __init__(self, notes: List[Note]):
        self.notes = notes
        self.title_to_id: Dict[str, str] = {}
        self._build_title_index()

    def _build_title_index(self):
        """Build an index of note titles to IDs."""
        for note in self.notes:
            # Use lowercase for case-insensitive matching
            self.title_to_id[note.title.lower()] = note.id

    def build_graph(self, include_tags: bool = True, include_backlinks: bool = True) -> Tuple[List[dict], List[dict]]:
        """Build graph nodes and edges."""
        nodes = []
        edges = []
        tag_notes: Dict[str, List[str]] = defaultdict(list)  # tag -> list of note IDs

        # Create note nodes
        for note in self.notes:
            node = GraphNode(
                id=note.id,
                title=note.title,
                tags=note.tags,
                node_type="note"
            )
            nodes.append(asdict(node))

            # Track which notes have which tags
            for tag in note.tags:
                tag_notes[tag].append(note.id)

        # Create tag nodes and edges
        if include_tags:
            for tag, note_ids in tag_notes.items():
                # Create tag node
                tag_id = f"tag:{tag}"
                tag_node = GraphNode(
                    id=tag_id,
                    title=f"#{tag}",
                    tags=[],
                    note_count=len(note_ids),
                    node_type="tag"
                )
                nodes.append(asdict(tag_node))

                # Create edges from notes to tags
                for note_id in note_ids:
                    edge = GraphEdge(
                        source=note_id,
                        target=tag_id,
                        edge_type="tag"
                    )
                    edges.append(asdict(edge))

        # Create backlink edges
        if include_backlinks:
            for note in self.notes:
                for backlink_title in note.backlinks:
                    # Find the target note by title
                    target_id = self.title_to_id.get(backlink_title.lower())
                    if target_id and target_id != note.id:
                        edge = GraphEdge(
                            source=note.id,
                            target=target_id,
                            edge_type="backlink"
                        )
                        edges.append(asdict(edge))

        return nodes, edges

    def get_all_tags(self) -> List[dict]:
        """Get all unique tags with their note counts."""
        tag_counts: Dict[str, int] = defaultdict(int)

        for note in self.notes:
            for tag in note.tags:
                tag_counts[tag] += 1

        return [
            {"tag": tag, "count": count}
            for tag, count in sorted(tag_counts.items(), key=lambda x: (-x[1], x[0]))
        ]


class GraphRequestHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP request handler for the graph visualization."""

    def __init__(self, *args, graph_builder: GraphBuilder = None, **kwargs):
        self.graph_builder = graph_builder
        super().__init__(*args, **kwargs)

    def do_GET(self):
        """Handle GET requests."""
        parsed_path = urlparse(self.path)

        if parsed_path.path == '/api/graph':
            self._serve_graph_data(parsed_path.query)
        elif parsed_path.path == '/api/tags':
            self._serve_tags()
        elif parsed_path.path == '/api/notes':
            self._serve_notes()
        elif parsed_path.path == '/' or parsed_path.path == '/index.html':
            self._serve_html()
        else:
            super().do_GET()

    def _serve_json(self, data: dict):
        """Serve JSON response."""
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def _serve_graph_data(self, query_string: str):
        """Serve graph data as JSON."""
        params = parse_qs(query_string)
        include_tags = params.get('tags', ['true'])[0].lower() == 'true'
        include_backlinks = params.get('backlinks', ['true'])[0].lower() == 'true'
        filter_tags = params.get('filter', [])

        nodes, edges = self.graph_builder.build_graph(include_tags, include_backlinks)

        # Filter by tags if specified
        if filter_tags:
            filter_set = set(filter_tags)
            # Get note IDs that have any of the filter tags
            filtered_note_ids = set()
            for node in nodes:
                if node['node_type'] == 'note':
                    if any(tag in filter_set for tag in node['tags']):
                        filtered_note_ids.add(node['id'])

            # Filter nodes
            filtered_nodes = []
            for node in nodes:
                if node['node_type'] == 'note' and node['id'] in filtered_note_ids:
                    filtered_nodes.append(node)
                elif node['node_type'] == 'tag' and node['title'][1:] in filter_set:
                    filtered_nodes.append(node)

            # Filter edges
            valid_ids = {n['id'] for n in filtered_nodes}
            filtered_edges = [e for e in edges if e['source'] in valid_ids and e['target'] in valid_ids]

            nodes, edges = filtered_nodes, filtered_edges

        self._serve_json({'nodes': nodes, 'edges': edges})

    def _serve_tags(self):
        """Serve list of all tags."""
        tags = self.graph_builder.get_all_tags()
        self._serve_json({'tags': tags})

    def _serve_notes(self):
        """Serve list of all notes."""
        notes = [
            {
                'id': note.id,
                'title': note.title,
                'tags': note.tags,
                'backlinks': note.backlinks
            }
            for note in self.graph_builder.notes
        ]
        self._serve_json({'notes': notes})

    def _serve_html(self):
        """Serve the main HTML page."""
        html_path = Path(__file__).parent / 'static' / 'index.html'
        if html_path.exists():
            self.send_response(200)
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            with open(html_path, 'rb') as f:
                self.wfile.write(f.read())
        else:
            self.send_error(404, 'index.html not found')

    def log_message(self, format, *args):
        """Suppress logging for cleaner output."""
        pass


def create_handler(graph_builder: GraphBuilder):
    """Create a request handler with the graph builder."""
    def handler(*args, **kwargs):
        return GraphRequestHandler(*args, graph_builder=graph_builder, **kwargs)
    return handler


def run_server(port: int = 8080, open_browser: bool = True):
    """Run the web server."""
    print("Bear Notes Graph Viewer")
    print("=" * 50)

    # Read notes from Bear database
    print("\nReading Bear Notes database...")
    try:
        reader = BearNotesReader()
        notes = reader.read_notes()
        print(f"Found {len(notes)} notes")
    except FileNotFoundError as e:
        print(f"\nError: {e}")
        print("\nTo use this app, you need Bear Notes installed on your Mac.")
        print("If Bear is installed, try opening it first to initialize the database.")
        return
    except Exception as e:
        print(f"\nError reading database: {e}")
        return

    # Build graph
    print("Building graph...")
    graph_builder = GraphBuilder(notes)
    tags = graph_builder.get_all_tags()
    print(f"Found {len(tags)} unique tags")

    # Create server
    handler = create_handler(graph_builder)

    # Change to the static directory for serving files
    static_dir = Path(__file__).parent / 'static'
    os.chdir(static_dir)

    with socketserver.TCPServer(("", port), handler) as httpd:
        url = f"http://localhost:{port}"
        print(f"\nServer running at {url}")
        print("Press Ctrl+C to stop the server")

        if open_browser:
            # Open browser in a separate thread to not block
            threading.Timer(0.5, lambda: webbrowser.open(url)).start()

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server...")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Bear Notes Graph Viewer")
    parser.add_argument("--port", type=int, default=8080, help="Port to run the server on")
    parser.add_argument("--no-browser", action="store_true", help="Don't open browser automatically")

    args = parser.parse_args()
    run_server(port=args.port, open_browser=not args.no_browser)
