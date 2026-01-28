# Bear Notes Graph Viewer

A visual graph viewer for [Bear Notes](https://bear.app/) that shows how your notes are connected through tags and backlinks - similar to the graph views in Obsidian and Roam Research.

![Bear Notes Graph](https://img.shields.io/badge/Bear-Notes-red?style=flat-square) ![Python](https://img.shields.io/badge/Python-3.7+-blue?style=flat-square) ![macOS](https://img.shields.io/badge/macOS-compatible-brightgreen?style=flat-square)

## Features

- **Interactive Graph Visualization**: See all your notes as an interactive force-directed graph
- **Tag Connections**: Notes are connected through shared tags (shown in blue)
- **Backlink Connections**: Wiki-style `[[backlinks]]` are visualized (shown in red)
- **Colorful Tag Palette**: Each tag gets its own vibrant color for easy identification
- **Tag Filtering**: Click tags in the sidebar to filter the graph to specific topics
- **Tag Sorting**: Sort tags by count, A-Z, or Z-A
- **Search**: Quickly find notes by title
- **Zoom & Pan**: Navigate large graphs with mouse wheel zoom and drag
- **Click to Open**: Click any note node to open it directly in Bear
- **Real-time Stats**: See counts of notes, tags, and connections

## Requirements

- **macOS** (Bear Notes is a macOS/iOS app)
- **Bear Notes** installed and opened at least once
- **Python 3.7+** (comes pre-installed on modern macOS)

## Installation

1. Clone or download this repository:
   ```bash
   git clone https://github.com/yourusername/Bear-Notes-Graph.git
   cd Bear-Notes-Graph
   ```

2. That's it! No additional dependencies required - the app uses Python's standard library.

## Usage

### Quick Start

Run the launcher script:
```bash
./run.sh
```

Or run directly with Python:
```bash
python3 bear_graph.py
```

The app will:
1. Read your Bear Notes database
2. Start a local web server on port 8080
3. Open your default browser to the graph view

### Command Line Options

```bash
python3 bear_graph.py --port 3000        # Use a different port
python3 bear_graph.py --no-browser       # Don't auto-open browser
```

### Using the Graph

- **Pan**: Click and drag the background
- **Zoom**: Use mouse wheel or trackpad scroll
- **Drag nodes**: Click and drag any node to reposition it
- **View note details**: Hover over a node to see its tags
- **Open note in Bear**: Click on a note node
- **Filter by tag**: Click a tag in the sidebar or click a tag node in the graph
- **Search**: Type in the search box to highlight matching notes
- **Toggle connections**: Use the Tags/Backlinks buttons to show/hide connection types
- **Sort tags**: Use the sort buttons (Count, A-Z, Z-A) to reorder the tag list

## How It Works

### Data Source

Bear Notes stores its data in a SQLite database at:
```
~/Library/Group Containers/9K33E3U3T4.net.shinyfrog.bear/Application Data/database.sqlite
```

The app reads this database in **read-only mode** - your notes are never modified.

### Graph Structure

- **Note Nodes** (purple circles): Each note becomes a node
- **Tag Nodes** (colored circles): Tags are shown as larger nodes, sized by usage count
- **Tag Links** (blue lines): Connect notes to their tags
- **Backlinks** (red lines): Connect notes that reference each other via `[[wiki links]]`

### Tag Detection

The app recognizes Bear's tag formats:
- Simple tags: `#tag`
- Multi-word tags: `#multi word tag#`
- Nested tags: `#parent/child`

### Backlink Detection

The app finds wiki-style links: `[[Note Title]]`

## Project Structure

```
Bear-Notes-Graph/
├── bear_graph.py      # Main Python application
├── run.sh             # Launcher script
├── static/
│   └── index.html     # Web interface with D3.js visualization
└── README.md          # This file
```

## Troubleshooting

### "Bear Notes database not found"

Make sure:
1. Bear Notes is installed on your Mac
2. You've opened Bear at least once to create the database
3. You haven't moved Bear's data to a custom location

### Graph is empty

- Check that you have notes in Bear (not in Trash)
- Make sure your notes have tags or backlinks to show connections

### Port already in use

Use a different port:
```bash
python3 bear_graph.py --port 3001
```

### Permission denied

Grant Terminal/your terminal app access to the Bear Notes folder in:
**System Preferences > Security & Privacy > Privacy > Files and Folders**

## Privacy

- All data stays on your Mac - nothing is sent to external servers
- The database is opened in read-only mode
- The web server only runs locally (localhost)

## Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests

## License

MIT License - feel free to use and modify as you like.

## Acknowledgments

- [Bear Notes](https://bear.app/) - The beautiful note-taking app
- [D3.js](https://d3js.org/) - For the graph visualization
- Inspired by graph views in [Obsidian](https://obsidian.md/) and [Roam Research](https://roamresearch.com/)
