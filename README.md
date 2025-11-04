# Image Collator (Replicate model)
This model collates multiple image URLs into a single arranged PNG output.
Use it to auto-arrange generated outputs (e.g., from Weavy Flux) into a grid or sequence.

## Example API usage
```bash
curl -X POST "https://api.replicate.com/v1/predictions"   -H "Authorization: Token REPLICATE_API_TOKEN"   -H "Content-Type: application/json"   -d '{
    "version": "MODEL_VERSION",
    "input": {
      "images": ["https://example.com/img1.png","https://example.com/img2.png"],
      "cols": 5,
      "spacing": 8,
      "bg_color": "#111111"
    }
  }'
```
