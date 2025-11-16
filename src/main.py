app='Hello Heroes'
print(app)
import random
import json
import os

# -----------------------------
# Persistent Story Data
# -----------------------------
SAVE_FILE = "story_seed.json"

def load_story_seed():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r") as f:
            return json.load(f)
    else:
        return {
            "survivors": {},
            "world_state": {},
            "inventory": {"food": 5, "medkits": 2, "ammo": 5},
            "relationships": {}
        }

def save_story_seed(seed):
    with open(SAVE_FILE, "w") as f:
        json.dump(seed, f, indent=4)

story_seed = load_story_seed()

# -----------------------------
# Data Definitions
# -----------------------------
characters = [
    {"name": "Alex", "trait": "Leader", "health": 100, "morale": 50},
    {"name": "Sam", "trait": "Scout", "health": 80, "morale": 60},
    {"name": "Jordan", "trait": "Fighter", "health": 120, "morale": 40},
    {"name": "Casey", "trait": "Medic", "health": 90, "morale": 70},
    {"name": "Riley", "trait": "Engineer", "health": 85, "morale": 60},
]

weapons = ["Baseball Bat", "Knife", "Pistol", "Crowbar", "Makeshift Spear"]

environments = ["Abandoned City", "Deserted Hospital", "Ruined Mall", "Forest Outskirts", "Subway Tunnels"]

missions = [
    "Rescue a survivor",
    "Find supplies",
    "Defend the safehouse",
    "Scout enemy territory",
    "Investigate strange noises",
]

bosses = [
    {"name": "Zombie Horde Leader", "level": 1, "health": 80},
    {"name": "Rogue Survivor Captain", "level": 2, "health": 120},
    {"name": "Mutated Behemoth", "level": 3, "health": 200},
]

# Dialogue Trees
dialogue_trees = [
    {
        "prompt": "A stranger asks for food.",
        "choices": {
            "1": {"text": "Give food.", "effect": {"morale": +5, "food": -1}},
            "2": {"text": "Refuse.", "effect": {"morale": -5}},
            "3": {"text": "Take prisoner.", "effect": {"morale": -10, "health": -10}},
        }
    },
    {
        "prompt": "A companion wants to scout alone.",
        "choices": {
            "1": {"text": "Allow them.", "effect": {"morale": +5}},
            "2": {"text": "Refuse.", "effect": {"morale": -5}},
            "3": {"text": "Go with them.", "effect": {"morale": +2}},
        }
    }
]

# -----------------------------
# Helper Functions
# -----------------------------
def choose_random_characters(n=2):
    return random.sample(characters, n)

def choose_random_weapon():
    return random.choice(weapons)

def choose_random_environment():
    return random.choice(environments)

def choose_random_mission():
    return random.choice(missions)

def choose_random_dialogue():
    return random.choice(dialogue_trees)

def apply_effects(character, effect):
    if "morale" in effect:
        character["morale"] += effect["morale"]
    if "health" in effect:
        character["health"] += effect["health"]
    for res in ["food", "medkits", "ammo"]:
        if res in effect:
            story_seed["inventory"][res] = max(story_seed["inventory"].get(res,0) + effect[res], 0)

def update_survivor_status(character):
    story_seed["survivors"][character["name"]] = "Alive" if character["health"] > 0 else "Dead"

def update_world_state(environment, success):
    story_seed["world_state"][environment] = "Safe" if success else "Dangerous"

def update_relationship(character_name, change):
    current = story_seed["relationships"].get(character_name, 50)
    story_seed["relationships"][character_name] = max(0, min(100, current + change))

# -----------------------------
# Dialogue Event
# -----------------------------
def dialogue_event(character, companions):
    dialogue = choose_random_dialogue()
    print(f"\n{dialogue['prompt']}")
    for key, choice in dialogue['choices'].items():
        print(f"{key}. {choice['text']}")
    selection = input("Choose an option: ")
    if selection in dialogue['choices']:
        effect = dialogue['choices'][selection]['effect']
        apply_effects(character, effect)
        for c in companions:
            apply_effects(c, effect)
        # Adjust relationships based on choice
        rel_change = 5 if selection == "1" else -5
        for c in companions:
            update_relationship(c["name"], rel_change)
        print(f"\nEffects applied. {character['name']} health: {character['health']}, morale: {character['morale']}")
    else:
        print("Invalid choice, nothing happens.")

# -----------------------------
# Boss Encounter
# -----------------------------
def boss_encounter(character, companions, boss):
    print(f"\nBoss Encounter: {boss['name']} (Level {boss['level']}, Health {boss['health']})")
    combined_health = character["health"] + sum([c["health"] for c in companions])
    while boss["health"] > 0 and combined_health > 0:
        action = input("Choose action: 1) Attack 2) Defend 3) Use item: ")
        damage = random.randint(10, 30)
        boss["health"] -= damage if action == "1" else random.randint(5,15)
        if boss["health"] <= 0:
            print(f"Boss {boss['name']} defeated!")
            update_world_state("Boss Area", True)
            return True
        # Boss attacks
        target = random.choice([character]+companions)
        boss_damage = random.randint(5, 20)
        target["health"] -= boss_damage
        print(f"{target['name']} took {boss_damage} damage! Health now: {target['health']}")
        combined_health = character["health"] + sum([c["health"] for c in companions])
    print(f"Boss {boss['name']} victory. Run failed.")
    update_world_state("Boss Area", False)
    return False

# -----------------------------
# Mission Event
# -----------------------------
def mission_event(character, companions, chapter):
    environment = choose_random_environment()
    mission = choose_random_mission()
    print(f"\nChapter {chapter} Mission: {mission} in {environment}")
    
    dialogue_event(character, companions)
    
    # Random combat/event
    outcome_roll = random.random()
    if outcome_roll < 0.3:
        damage = random.randint(10,25)
        character["health"] -= damage
        print(f"Disaster struck! {character['name']} lost {damage} health. Current health: {character['health']}")
    elif outcome_roll < 0.6:
        print(f"The mission in {environment} was successful!")
    else:
        victim = random.choice(companions)
        damage = random.randint(5,20)
        victim["health"] -= damage
        print(f"{victim['name']} got injured! Lost {damage} health. Current health: {victim['health']}")
    
    update_world_state(environment, character["health"] > 0)

# -----------------------------
# Multi-Chapter Run
# -----------------------------
def start_run():
    print("\n=== New Run Started ===")
    
    main_character = choose_random_characters(1)[0]
    companions = choose_random_characters(2)
    companions = [c for c in companions if c["name"] != main_character["name"]]
    
    weapon = choose_random_weapon()
    
    print(f"\nMain Character: {main_character['name']} ({main_character['trait']}) with weapon {weapon}")
    print("Companions: " + ", ".join([f"{c['name']} ({c['trait']})" for c in companions]))
    print("Inventory:", story_seed["inventory"])
    
    chapters = 3
    for chapter in range(1, chapters+1):
        mission_event(main_character, companions, chapter)
        # Random boss encounter in last chapter
        if chapter == chapters:
            boss = random.choice(bosses)
            boss_encounter(main_character, companions, boss)
        if main_character["health"] <= 0:
            print(f"\n{main_character['name']} has died. Run over.")
            update_survivor_status(main_character)
            for c in companions:
                update_survivor_status(c)
            save_story_seed(story_seed)
            return False
    
    print(f"\nRun Completed! {main_character['name']} survived with {main_character['health']} health and morale {main_character['morale']}.")
    update_survivor_status(main_character)
    for c in companions:
        update_survivor_status(c)
    
    print("Relationships:", story_seed["relationships"])
    save_story_seed(story_seed)
    return True

# -----------------------------
# Game Execution
# -----------------------------
if __name__ == "__main__":
    keep_playing = True
    while keep_playing:
        start_run()
        print("\n=== Persistent Story Seed ===")
        print(json.dumps(story_seed, indent=4))
        
        cont = input("\nStart a new run? (y/n): ")
        if cont.lower() != "y":
            keep_playing = False
    
    print("Thanks for playing!")