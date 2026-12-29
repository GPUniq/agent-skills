# GPUniq client recipes

These examples construct server-side clients. Use a project-scoped secret named `GPUNIQ_API_KEY` and a verified `GPUNIQ_MODEL` slug. Use the project's installed SDK and test against a mock transport first. Executing a generation sends the prompt and can incur charges.

## Python, OpenAI Chat Completions

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["GPUNIQ_API_KEY"],
    base_url="https://api.gpuniq.com/v1/openai",
    timeout=60.0,
    max_retries=0,
)

def complete(prompt: str):
    return client.chat.completions.create(
        model=os.environ["GPUNIQ_MODEL"],
        messages=[{"role": "user", "content": prompt}],
    )
```

Use `choices[0].message.content` for a text answer. Check tool calls before assuming content is present. For a stream request usage with `stream_options={"include_usage": True}` and keep reading the final usage-only chunk even when choices are empty.

## JavaScript, OpenAI Responses

```js
import OpenAI from "openai";

const { GPUNIQ_API_KEY, GPUNIQ_MODEL } = process.env;
if (!GPUNIQ_API_KEY || !GPUNIQ_MODEL) throw new Error("Missing GPUniq configuration");
const client = new OpenAI({
  apiKey: GPUNIQ_API_KEY,
  baseURL: "https://api.gpuniq.com/v1/openai",
  timeout: 60000,
  maxRetries: 0,
});
export const respond = input => client.responses.create({ model: GPUNIQ_MODEL, input });
```

Use `output_text` for plain text and retain typed output items when tools are involved. Do not parse a Responses event as a Chat Completions delta.

## Other clients

- For Anthropic Messages, use `Anthropic(api_key=os.environ["GPUNIQ_API_KEY"], base_url="https://api.gpuniq.com", max_retries=0)` from the Python Anthropic SDK. Keep native Messages fields, including a supported `max_tokens`. Read content blocks by type.
- Use [embedding and rerank guidance](https://docs.gpuniq.com/llm/embeddings) for vector dimensions and query/document ordering. Do not mix embedding spaces in an index.
- In an offline test, use a dummy credential and an in-memory SDK transport. Assert the resulting hostname, exact path, request shape and a redacted error response. No fallback to a network transport.
