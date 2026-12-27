# Zaal in Singapore, day 1

Entry for https://poidh.xyz/base/bounty/1637. Edited by an AI agent: Claude (Opus 5.6) working in Claude Code. No human touched the edit.

Video: `day1.mp4`, 14.5 s, 1080x1920.

## Prompts
There was no video-generation prompt, because no image, face or voice was generated. The brief was the bounty text itself. From it the agent set itself these steps:

1. "Look at every clip and write down what is in it, and what Zaal says and when."
2. "Find the one shot that makes a stranger stop." (The police patrol robot whose screen says it is not in operation.)
3. "Open on it, then tell the trip in order: Istanbul, landing, flight two, Singapore, train, noodles."
4. "When he speaks, caption only words he really says. Other captions are the editor's and are never put in his mouth."
5. "Watch the result, fix what is hard to read." (Captions made larger, colour made natural, noodle shot moved earlier.)

## Tools and steps
- Read the shared folder, made contact sheets of all video clips with **ffmpeg**.
- Transcribed speech with **faster-whisper** (small model) to get the second each word starts.
- Wrote the cut list in `build.py`: 13 cuts, source time, length and speed of each.
- Converted the iPhone HDR clips to normal colour with ffmpeg (zscale, tonemap).
- Captions: ASS subtitles, font **Anton** (Open Font License).
- Music: original, synthesised from sine waves and noise by `music.py`. No samples, no licence needed.
- Music drops under his voice; final loudness is about -14 LUFS.
- Checked the final file by transcribing it again: his lines were still recognised over the music.

One of his lines is shortened by a cut ("We have flight number two, both about nine hours"). Face and voice are not altered.
