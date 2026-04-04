import myclaw
from config import CONFIG

print('Config loaded successfully:')
print(CONFIG)
print('OpenAI config:')
print(CONFIG.get('openai', {}))
