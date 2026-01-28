# ReverseVideo

A simple CLI tool to reverse video clips with optional trimming.

## Requirements

- Python 3.8+
- FFmpeg (must be on PATH)

## Installation

```bash
pip install -e .
```

Or run directly:

```bash
python reversevideo.py input.mp4
```

## Usage

```bash
reversevideo input.mp4 [--start TIME] [--end TIME] [--output FILE]
```

### Time Formats

- Seconds: `30`, `30.5`
- Minutes:Seconds: `1:30`, `01:30.5`
- Hours:Minutes:Seconds: `00:01:30`, `01:30:00.5`

### Examples

```bash
# Reverse entire video
reversevideo clip.mp4

# Skip first 10 seconds, reverse the rest
reversevideo clip.mp4 --start 10

# Reverse only the first 30 seconds
reversevideo clip.mp4 --end 30

# Reverse segment from 10s to 30s
reversevideo clip.mp4 --start 10 --end 30

# Specify output file
reversevideo clip.mp4 --output reversed_clip.mp4

# Show FFmpeg output
reversevideo clip.mp4 --verbose
```

### Options

| Option | Short | Description |
|--------|-------|-------------|
| `--start` | `-s` | Start time (trims beginning) |
| `--end` | `-e` | End time (trims end) |
| `--output` | `-o` | Output file (default: `input_reversed.ext`) |
| `--verbose` | `-v` | Show FFmpeg output |

## How It Works

- **No flags**: Reverses the entire video
- **`--start` only**: Trims from the start, reverses what remains
- **`--end` only**: Reverses from beginning to end time
- **Both flags**: Extracts segment between start and end, reverses it

Output is saved in the same folder as the input with `_reversed` suffix.

## License

MIT
