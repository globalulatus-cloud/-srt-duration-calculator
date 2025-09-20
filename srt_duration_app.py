import streamlit as st
import zipfile
import os
import re
from datetime import timedelta
import tempfile

def parse_srt_duration(file_path):
    """Parse an SRT file and return its duration in seconds."""
    time_pattern = re.compile(
        r"(\d{2}):(\d{2}):(\d{2}),(\d{3}) --> (\d{2}):(\d{2}):(\d{2}),(\d{3})"
    )
    last_end = timedelta()

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            match = time_pattern.search(line)
            if match:
                *_, h2, m2, s2, ms2 = map(int, match.groups())
                end_time = timedelta(hours=h2, minutes=m2, seconds=s2, milliseconds=ms2)
                if end_time > last_end:
                    last_end = end_time
    return last_end.total_seconds()

def process_zip(zip_bytes):
    """Extract SRTs from uploaded zip and calculate total duration."""
    with tempfile.TemporaryDirectory() as tmpdir:
        zip_path = os.path.join(tmpdir, "upload.zip")
        with open(zip_path, "wb") as f:
            f.write(zip_bytes.getbuffer())
        
        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(tmpdir)

        srt_files = [
            os.path.join(tmpdir, f)
            for f in os.listdir(tmpdir)
            if f.lower().endswith(".srt")
        ]

        total_seconds = sum(parse_srt_duration(f) for f in srt_files)
        return total_seconds / 60

# Streamlit UI
st.title("🎬 SRT Duration Calculator")
uploaded_file = st.file_uploader("Upload a ZIP file with SRTs", type=["zip"])

if uploaded_file is not None:
    total_minutes = process_zip(uploaded_file)
    st.success(f"✅ Total duration: {total_minutes:.2f} minutes")
