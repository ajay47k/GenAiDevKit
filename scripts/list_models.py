import sys
sys.path.insert(0, '.')
from apps.api.app.core.config import get_settings
import google.generativeai as genai

s = get_settings()
genai.configure(api_key=s.gemini_api_key)
models = list(genai.list_models())

print("\n" + "="*90)
print("ALL 45 AVAILABLE GEMINI MODELS")
print("="*90 + "\n")

generative = []
embedding = []
other = []

for model in models:
    name = model.name.replace("models/", "")
    input_limit = getattr(model, "input_token_limit", None)
    output_limit = getattr(model, "output_token_limit", None)
    methods = list(getattr(model, "supported_generation_methods", []))
    
    model_info = {
        "full_name": model.name,
        "name": name,
        "input_tokens": f"{input_limit:,}" if input_limit else "N/A",
        "output_tokens": f"{output_limit:,}" if output_limit else "N/A",
        "methods": methods
    }
    
    if "embedding" in name:
        embedding.append(model_info)
    elif any(x in name for x in ["gemini", "pro", "flash"]):
        generative.append(model_info)
    else:
        other.append(model_info)

# Print Generative Models
if generative:
    print(" GENERATIVE MODELS (Chat/Text Generation):")
    print("-" * 90)
    for i, m in enumerate(generative, 1):
        print(f"\n{i:2d}. {m['name']}")
        print(f"     Input Tokens:  {m['input_tokens']:<15} Output Tokens: {m['output_tokens']}")
        if m['methods']:
            print(f"     Methods: {', '.join(m['methods'])}")

# Print Embedding Models  
if embedding:
    print("\n\n EMBEDDING MODELS (Vectorization):")
    print("-" * 90)
    for i, m in enumerate(embedding, 1):
        print(f"\n{i:2d}. {m['name']}")
        if m['methods']:
            print(f"     Methods: {', '.join(m['methods'])}")

# Print Other Models
if other:
    print("\n\n OTHER MODELS:")
    print("-" * 90)
    for i, m in enumerate(other, 1):
        print(f"\n{i:2d}. {m['name']}")

print("\n" + "="*90)
print(f"SUMMARY: {len(generative)} Generative | {len(embedding)} Embedding | {len(other)} Other = {len(models)} TOTAL")
print("="*90)

print("\n RECOMMENDED MODELS:")
print("    gemini-2.5-flash    Latest, fastest, default choice")
print("    gemini-2.5-pro      Latest, most capable")
print("    gemini-2.0-flash    Stable, good performance")
print("\nTo use a model, update your .env:")
print("   GEMINI_MODEL=gemini-2.5-flash")
