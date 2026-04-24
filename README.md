# philfacts

Delivers philosophy facts by querying the Wikidata knowledge graph with random SPARQL queries. Then runs it through a generative AI to format raw data into an engaging post. SymbolicAI+GenAI. Content is grounded, no hallucinations.

## Live bot

Bluesky account: [@philfacts.bsky.social](https://bsky.app/profile/philfacts.bsky.social)

## How it works

### Wikidata + SPARQL

The bot uses SPARQL to query the Wikidata graph for entities and relationships that can be turned into a “did you know…” style post.

At a high level:

- It issues SPARQL queries against Wikidata’s public endpoint.
- It takes the returned bindings (labels, IDs, and selected relations) and normalizes them into a small Python dictionary.
- It uses Wikidata IDs (QIDs like `Q9391`) to include an attribution link back to Wikidata in the final post.

If you want to tweak the content, the best place to start is adjusting the SPARQL queries (what relationships are allowed, what gets filtered out, and what extra fields you fetch for context).

### AI formatting (grounded output)

The AI step is only used to *format* the already-retrieved Wikidata facts into a short, engaging post (with constraints like length and hashtags). The underlying facts come from the SPARQL result.

## Setup and run locally

Create a virtualenv and install deps:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Provide credentials either via environment variables or a local `config.py` (which is gitignored).

```bash
API_KEY="..."
login="your-handle.bsky.social"
password="your-app-password"
```

Run the bot:

```bash
python know.py
```

## License

MIT

## Acknowledgments

- [Wikidata](https://www.wikidata.org/)
- [SPARQL](https://www.w3.org/TR/sparql11-query/)
- [Python](https://www.python.org/)
- [Bluesky API](https://bsky.app/docs/api/)
