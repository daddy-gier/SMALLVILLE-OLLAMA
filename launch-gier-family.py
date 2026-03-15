"""
Gier Family + TechVille Labs — Smallville Electric Ant Farm
Loads 6 AI agents and runs forever. No typing needed. Just watch.
Agents: Arianna Gier, Lee Gier, Maria Lopez, Sam Chen, Jordan Wright, Casey Park
"""
import sys, os, subprocess, datetime, signal

# Set working dir so all relative paths in reverie.py work
os.chdir(r'C:\Users\Gierl\Documents\GitHub\generative_agents\reverie\backend_server')
sys.path.insert(0, '.')

from reverie import ReverieServer

# Use timestamp so each run gets its own save slot
ts = datetime.datetime.now().strftime("%m%d_%H%M")
fork   = "base_the_ville_gier_family"
target = f"gier_family_{ts}"

print()
print("  ============================================================")
print("   ELECTRIC ANT FARM  --  Smallville AI Village")
print("  ============================================================")
print("   Residents:")
print("     Arianna Gier   - cafe owner, Valentine's party planner")
print("     Lee Gier       - developer/entrepreneur")
print("     Maria Lopez    - college student")
print("     Sam Chen       - CEO, TechVille Labs AI startup")
print("     Jordan Wright  - Lead Developer, TechVille Labs")
print("     Casey Park     - UI/UX Designer, TechVille Labs")
print()
print(f"  Sim code : {target}")
print("  Loading village...")

try:
    rs = ReverieServer(fork, target)
except Exception as e:
    import traceback
    print(f"\n  ERROR loading: {e}")
    traceback.print_exc()
    input("\n  Press Enter to exit...")
    sys.exit(1)

# Ensure movement dir exists — reverie.py crashes writing movement files without it
storage_root = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    'environment', 'frontend_server', 'storage'
)
os.makedirs(os.path.join(storage_root, target, 'movement'), exist_ok=True)

# Open browser to live view
subprocess.Popen('start http://localhost:8000/simulator_home', shell=True)

print()
print("  Village loaded! Browser opening...")
print("  Running forever -- press Ctrl+C to save and stop.")
print("  ============================================================")
print()

# Electric ant farm: run forever in 500-step chunks, auto-save every chunk
def save_and_exit(sig=None, frame=None):
    print("\n  Saving village state...")
    try:
        rs.save()
        print("  Saved! Goodbye.")
    except Exception:
        pass
    sys.exit(0)

signal.signal(signal.SIGINT, save_and_exit)
signal.signal(signal.SIGTERM, save_and_exit)

try:
    while True:
        rs.start_server(500)   # run 500 steps (~83 min sim time), then auto-save
        rs.save()
        print(f"  [Auto-saved at step {rs.step}] Running more...")
except Exception as e:
    import traceback
    print(f"\n  Simulation error: {e}")
    traceback.print_exc()
    save_and_exit()
