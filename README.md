# Bear-Notes-Graph
This is my attempt to create a graph view for Bear Notes.

## Mac Installation Guide

Follow these step-by-step instructions to install and run Bear Notes Graph on your Mac.

### Prerequisites

- **macOS** (required - Bear Notes is a Mac/iOS app)
- **Bear Notes app** installed and opened at least once (so the database exists)
- **Python 3** (comes pre-installed on modern Macs, or install from [python.org](https://www.python.org/downloads/))

### Step 1: Open Terminal

1. Press `Cmd + Space` to open Spotlight
2. Type `Terminal` and press Enter
3. A Terminal window will open

### Step 2: Choose Where to Download

Navigate to where you want to store the app (e.g., your home folder or Documents):

```bash
cd ~/Documents
```

### Step 3: Download the Code from GitHub

**Option A: Using Git (recommended)**

If you have Git installed:
```bash
git clone https://github.com/AndEliRich/Bear-Notes-Graph.git
```

**Option B: Download ZIP (no Git required)**

1. Go to https://github.com/AndEliRich/Bear-Notes-Graph
2. Click the green **"Code"** button
3. Click **"Download ZIP"**
4. Double-click the downloaded ZIP to extract it
5. Move the extracted folder to your desired location (e.g., Documents)

### Step 4: Navigate to the Project Folder

```bash
cd Bear-Notes-Graph
```

If you downloaded the ZIP, the folder might be named `Bear-Notes-Graph-main`:
```bash
cd Bear-Notes-Graph-main
```

### Step 5: Switch to the Application Branch

The main application code is on a specific branch. Switch to it:

```bash
git fetch origin claude/bear-notes-graph-viewer-fq5p6
git checkout claude/bear-notes-graph-viewer-fq5p6
```

> **Note for ZIP downloads:** If you downloaded via ZIP, you'll need to download the ZIP from the correct branch instead. On GitHub, click the branch dropdown, select `claude/bear-notes-graph-viewer-fq5p6`, then download.

### Step 6: Run the Application

**Option A: Using the run script**
```bash
./run.sh
```

If you get a "permission denied" error, first run:
```bash
chmod +x run.sh
./run.sh
```

**Option B: Using Python directly**
```bash
python3 bear_graph.py
```

### Step 7: View Your Graph

1. The app will automatically open your default web browser
2. Navigate to `http://localhost:8080` if it doesn't open automatically
3. You'll see an interactive graph of all your Bear notes!

### Using the Graph

- **Zoom**: Scroll to zoom in/out
- **Pan**: Click and drag the background
- **Move nodes**: Click and drag any node
- **Click a note**: Opens that note in Bear
- **Click a tag**: Filters to show only notes with that tag
- **Search**: Use the search box to find specific notes
- **Toggle**: Show/hide tag connections and backlinks using the buttons

### Stopping the Server

Press `Ctrl + C` in the Terminal window to stop the server.

### Troubleshooting

**"Bear Notes database not found"**
- Make sure Bear Notes is installed on your Mac
- Open Bear Notes at least once before running this app
- The database is created when you first open Bear

**"Python not found"**
- Install Python 3 from https://www.python.org/downloads/
- Or install via Homebrew: `brew install python3`

**"Permission denied" when running run.sh**
```bash
chmod +x run.sh
```

**Port 8080 already in use**
Run on a different port:
```bash
python3 bear_graph.py --port 8888
```

**Browser doesn't open automatically**
```bash
python3 bear_graph.py --no-browser
```
Then manually open http://localhost:8080 in your browser.

### Command Line Options

```bash
python3 bear_graph.py --help
```

| Option | Description |
|--------|-------------|
| `--port PORT` | Run server on a different port (default: 8080) |
| `--no-browser` | Don't automatically open the browser |

---

## How It Works

The app reads your Bear Notes directly from the local SQLite database (read-only, your notes are never modified). It extracts:

- Note titles
- Tags (including nested tags like `#project/work`)
- Backlinks (wiki-style links like `[[Note Title]]`)

Then it displays everything as an interactive force-directed graph using D3.js.
