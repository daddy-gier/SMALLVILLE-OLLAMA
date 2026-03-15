# ─── Ollama / Generative Agents Config ──────────────────────────────────────
# Patched for local Ollama — no OpenAI key needed.
openai_api_key = "ollama"   # placeholder; actual calls route to localhost:11434
key_owner = "Lee Gier"

maze_assets_loc = "../../environment/frontend_server/static_dirs/assets"
env_matrix = f"{maze_assets_loc}/the_ville/matrix"
env_visuals = f"{maze_assets_loc}/the_ville/visuals"

fs_storage = "../../environment/frontend_server/storage"
fs_temp_storage = "../../environment/frontend_server/temp_storage"

collision_block_id = "32125"

# Verbose
debug = True
