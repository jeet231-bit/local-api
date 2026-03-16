# WeryAI Video Skill

<description>
Generates AI videos from text prompts via WeryAI API (Sora, Kling AI, Google Veo).
</description>

<capabilities>
- Text-to-Video generation
</capabilities>

<usage>
```bash
node /Users/king/weryai-video-skill/weryai-video.js "<english_prompt>"
```
</usage>

<rules>
1. Always translate the user's prompt to English before execution.
2. Provide specific, detailed prompts describing motion, camera angle, and subject.
3. The script will output "Success! Video URL: <URL>".
4. Return the video URL to the user (do NOT use markdown image syntax `![]()` for videos).
</rules>