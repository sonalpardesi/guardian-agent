from google import genai

client = genai.Client(api_key="AIzaSyCdYIZYTtCKKdOj-R2kgFmyP_Ba71rgs78")

print("Available models for your API key:")
for model in client.models.list():
    print(f" - {model.name}")