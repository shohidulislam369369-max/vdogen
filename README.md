# VDO Gen — OpenVideo Studio

An open-source, self-hostable AI video creation workspace. Developer preview.

## Quick start
1. Install Python 3.11+, Node.js 20+, and FFmpeg.
2. Copy `.env.example` to `.env` in the project root.
3. Add your Replicate API token to the backend environment only:
   `REPLICATE_API_TOKEN=your_token`
4. Start the backend and frontend using the instructions in the source bundle.

## Replicate model
The current adapter targets `minimax/video-01` using Replicate's model endpoint and the supplied schema fields `prompt` and `prompt_optimizer`. It does not send duration or aspect-ratio fields because those were not present in the supplied schema example.

Generation is paid. Check current Replicate pricing before submitting. This preview does not calculate exact job cost or enforce a spend-confirmation dialog.

## Security
Never commit API tokens, .env files, generated media, or database files. This project is a developer preview, not a public multi-user SaaS. Add authentication, per-user secret storage, quotas, spend controls, private storage, abuse protection, and production monitoring before public deployment.

## License
MIT.
