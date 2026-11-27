# VDO Gen — OpenVideo Studio

An open-source, self-hostable AI video creation workspace. Current GitHub bootstrap release: **0.1.0**. The broader React + FastAPI developer-preview source bundle is available separately in this conversation.

## Quick start

Requirements: Python 3.11+.

1. Clone this repository.
2. Create a virtual environment and install dependencies:
   `python -m venv .venv`
   `source .venv/bin/activate` (Windows: `.venv\\Scripts\\activate`)
   `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your Replicate token.
4. Run: `uvicorn app:app --host 127.0.0.1 --port 8000`
5. Open http://127.0.0.1:8000.

## Replicate: MiniMax Video-01

The app calls:

`POST https://api.replicate.com/v1/models/minimax/video-01/predictions`

with the model inputs:

```json
{
  "input": {
    "prompt": "your video prompt",
    "prompt_optimizer": true
  }
}
```

No duration or aspect-ratio fields are sent because they were not present in the schema example supplied by the project owner. Check the current model schema and pricing before generation. Video generation is paid.

## Security and limitations

- The Replicate token stays on the server and is never sent to the browser.
- Bind to localhost for personal testing. This bootstrap app has no user authentication, quotas, or spend-confirmation workflow and must not be exposed as a public multi-user service.
- Real generation requires your own Replicate account and token. No real API call has been made from this environment.
- Add authentication, encrypted per-user credentials, spend controls, durable background workers, private media storage, abuse protection, and security review before public deployment.

MIT License.
