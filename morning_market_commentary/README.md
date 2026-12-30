# China morning market commentary

An agent skill that builds a bilingual (English/中文) market commentary as a single HTML file.
Scripts fetch data and render the layout; the model searches and writes the commentary.

## Setup
    pip install -r requirements.txt
    echo 'YOUR_FRED_KEY' > ~/.fred_api_key

Copy this folder into your agent's skills directory (for Qwen Code, `~/.qwen/skills/`) and ask for today's commentary.

## Limits
- Some figures come from web search and may be missing or wrong. Check them before use.
- Data belongs to its providers (FRED, AKShare sources and others); check their terms before redistributing.
- Views are illustrative and are not investment advice.
