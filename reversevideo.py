#!/usr/bin/env python3
"""
ReverseVideo - Reverse video clips with optional trimming.

Usage:
    reversevideo input.mp4 [--start TIME] [--end TIME]

Time formats: seconds (30), minutes:seconds (1:30), or HH:MM:SS (00:01:30)
"""

import argparse
import subprocess
import sys
import re
import shutil
from pathlib import Path


def parse_time(time_str: str) -> float:
    """
    Parse time string to seconds.
    Accepts: 30, 30.5, 1:30, 01:30, 1:30.5, 00:01:30, 00:01:30.5
    """
    if time_str is None:
        return None
    
    time_str = time_str.strip()
    
    # Try pure float first (seconds)
    try:
        return float(time_str)
    except ValueError:
        pass
    
    # Try HH:MM:SS or MM:SS format
    parts = time_str.split(':')
    if len(parts) == 2:
        # MM:SS
        try:
            minutes, seconds = parts
            return int(minutes) * 60 + float(seconds)
        except ValueError:
            pass
    elif len(parts) == 3:
        # HH:MM:SS
        try:
            hours, minutes, seconds = parts
            return int(hours) * 3600 + int(minutes) * 60 + float(seconds)
        except ValueError:
            pass
    
    raise ValueError(f"Invalid time format: '{time_str}'. Use seconds (30), MM:SS (1:30), or HH:MM:SS (00:01:30)")


def format_time(seconds: float) -> str:
    """Format seconds as HH:MM:SS.ms for FFmpeg."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = seconds % 60
    return f"{hours:02d}:{minutes:02d}:{secs:06.3f}"


def check_ffmpeg() -> bool:
    """Check if FFmpeg is available."""
    return shutil.which('ffmpeg') is not None


def get_video_duration(input_path: Path) -> float:
    """Get video duration using ffprobe."""
    cmd = [
        'ffprobe', '-v', 'error',
        '-show_entries', 'format=duration',
        '-of', 'default=noprint_wrappers=1:nokey=1',
        str(input_path)
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return float(result.stdout.strip())
    except (subprocess.CalledProcessError, ValueError) as e:
        raise RuntimeError(f"Could not determine video duration: {e}")


def reverse_video(
    input_path: str,
    output_path: str = None,
    start_time: float = None,
    end_time: float = None,
    verbose: bool = False
) -> Path:
    """
    Reverse a video with optional trimming.
    
    Args:
        input_path: Path to input video
        output_path: Path to output video (default: input_reversed.ext)
        start_time: Start time in seconds (trim beginning)
        end_time: End time in seconds (trim end)
        verbose: Print FFmpeg output
    
    Returns:
        Path to output file
    """
    input_path = Path(input_path)
    
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")
    
    if not check_ffmpeg():
        raise RuntimeError("FFmpeg not found. Please install FFmpeg and ensure it's on your PATH.")
    
    # Generate output path
    if output_path is None:
        output_path = input_path.parent / f"{input_path.stem}_reversed{input_path.suffix}"
    else:
        output_path = Path(output_path)
    
    # Build FFmpeg command
    cmd = ['ffmpeg', '-y']  # -y to overwrite
    
    # Input seeking (fast seek before input for start time)
    if start_time is not None:
        cmd.extend(['-ss', format_time(start_time)])
    
    cmd.extend(['-i', str(input_path)])
    
    # Output duration (for end time trimming)
    if end_time is not None:
        if start_time is not None:
            # Duration is end - start
            duration = end_time - start_time
        else:
            # Duration is just end time (from beginning)
            duration = end_time
        cmd.extend(['-t', format_time(duration)])
    
    # Video and audio filters to reverse
    cmd.extend([
        '-vf', 'reverse',
        '-af', 'areverse',
        str(output_path)
    ])
    
    if verbose:
        print(f"Running: {' '.join(cmd)}")
    
    # Run FFmpeg
    result = subprocess.run(
        cmd,
        capture_output=not verbose,
        text=True
    )
    
    if result.returncode != 0:
        error_msg = result.stderr if not verbose else "See output above"
        raise RuntimeError(f"FFmpeg failed: {error_msg}")
    
    return output_path


def main():
    parser = argparse.ArgumentParser(
        description='Reverse video clips with optional trimming.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Time formats:
  30        Seconds
  1:30      Minutes:Seconds  
  00:01:30  Hours:Minutes:Seconds

Examples:
  reversevideo clip.mp4                    Reverse entire video
  reversevideo clip.mp4 --start 10         Skip first 10s, reverse rest
  reversevideo clip.mp4 --end 30           Reverse first 30s only
  reversevideo clip.mp4 --start 10 --end 30   Reverse from 10s to 30s
'''
    )
    
    parser.add_argument('input', help='Input video file')
    parser.add_argument('--start', '-s', metavar='TIME',
                        help='Start time (trims beginning)')
    parser.add_argument('--end', '-e', metavar='TIME',
                        help='End time (trims end)')
    parser.add_argument('--output', '-o', metavar='FILE',
                        help='Output file (default: input_reversed.ext)')
    parser.add_argument('--verbose', '-v', action='store_true',
                        help='Show FFmpeg output')
    
    args = parser.parse_args()
    
    try:
        start = parse_time(args.start)
        end = parse_time(args.end)
        
        # Validate time range
        if start is not None and end is not None and start >= end:
            print(f"Error: Start time ({args.start}) must be before end time ({args.end})", file=sys.stderr)
            sys.exit(1)
        
        output = reverse_video(
            args.input,
            output_path=args.output,
            start_time=start,
            end_time=end,
            verbose=args.verbose
        )
        
        print(f"Created: {output}")
        
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
