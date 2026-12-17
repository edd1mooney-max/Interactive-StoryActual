import os
import streamlit as st
from dotenv import load_dotenv
from google import genai
if load_dotenv is not None:
    load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None
import random

WEAPONS = {"Sword and Shield": {"damage": random.randint(10,35)},"Spear": {"damage": random.randint(15,40)},"Bow and arrows": {"damage": random.randint(10,25)},}

TROLL_DAMAGE_BY_WEAPON = {"Sword and Shield":{"damage": 22},"Spear": {"damage":30},"Bow and arrows": {"damage": 24}}

ITEM_PRICES = {"Deer hide": 20,"Boar meat": 20,"Wolf pelt": 30,"Healing potion": 20,}





def player_attack_damage():
    for weapon, stats in WEAPONS.items():
        if weapon in st.session_state.inventory:
            return stats["damage"]

def troll_damage():
    for weapon, stats in TROLL_DAMAGE_BY_WEAPON.items():
        if weapon in st.session_state.inventory:
            return stats["damage"]

def sell_item(item_name):
    """Sell one copy of an inventory item."""
    if item_name in st.session_state.inventory:
        st.session_state.inventory.remove(item_name)
        st.session_state.coins += ITEM_PRICES[item_name]
        st.success(f"Sold {item_name} for {ITEM_PRICES[item_name]} coins.")
    else:
        st.warning(f"You do not have any {item_name}.")

def buy_potion():
    """Buy a healing potion if the player has enough coins."""
    potion_price = ITEM_PRICES["Healing potion"]
    if st.session_state.coins >= potion_price:
        st.session_state.coins -= potion_price
        st.session_state.inventory.append("Healing potion")
        st.success("Bought 1 Healing potion.")
    else:
        st.warning("You do not have enough coins.")

def use_potion():
    """Use a potion to restore up to 50 health."""
    if "Healing potion" not in st.session_state.inventory:
        st.warning("You do not have a Healing potion.")
    elif st.session_state.health >= st.session_state.max_health:
        st.info("Your health is already full.")
    else:
        st.session_state.inventory.remove("Healing potion")
        healed = min(50, st.session_state.max_health - st.session_state.health)
        st.session_state.health += healed
        st.success(f"You restored {healed} health.")

def take_damage(amount):
    """Reduce player health, stopping at zero."""
    st.session_state.health = max(0, st.session_state.health - amount)
    st.warning(f"You took {amount} damage! Health: {st.session_state.health}/{st.session_state.max_health}")


def troll_turn():
    damage = troll_damage()
    st.session_state.health = max(0, st.session_state.health - damage)
    if st.session_state.health == 0:
        st.session_state.result_type = "fail"
        st.rerun()


def start_game(name):
    """Set the same starting values and five-room route as the final app."""
    st.session_state.game_started = True
    st.session_state.player_name = name
    st.session_state.result_type = ""
    st.session_state.health = 100
    st.session_state.max_health = 100
    st.session_state.coins = 0
    st.session_state.inventory = []
    st.session_state.rooms = ["cave", "plains", "village",
        "shop", "inn", "bridge", "village2"]
    st.session_state.room_number = 0
    st.session_state.chest_searched = False
    st.session_state.hunt_complete = False
    st.session_state.hunt_result = ""
    st.session_state.boar_complete = False
    st.session_state.wolf_complete = False
    st.session_state.listened_to_rumours = False
    st.session_state.troll_started = False
    st.session_state.troll_health = 100
    st.session_state.troll_max_health = 100
    st.session_state.storys = {}
 
def show_room(title, description):
    """Display a room heading and its description."""
    st.header(title)
    st.write(description)
 
def generate_story(room, action, outcome, fallback):
    """Ask Gemini to narrate an event, as in the final app."""
    if client is None:
        return fallback
 
    inventory_text = ", ".join(st.session_state.inventory)
 
    prompt =f"""
You are the storyteller for a dark fantasy adventure game called Adventurer's Road.
 
Player: {st.session_state.player_name}
Room: {room}
Health: {st.session_state.health} / {st.session_state.max_health}
Inventory: {inventory_text}
 
Action: {action}
Outcome: {outcome}
 
Describe what happens in 30-50 words.
 
Use second person.
Use atmospheric fantasy language.
Do not change the outcome.
Do not change health or inventory.
Do not introduce new choices.   
 
"""
    try:
        interaction = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=prompt,
            generation_config={"thinking_level": "minimal"}
        )
        if interaction.output_text:
            return interaction.output_text
        return fallback
    except Exception as error:
        st.error(f"Gemini error: {error} ")
        return fallback

def show_narrated_scene(scene, title, description):
    st.header(title)
    if scene not in st.session_state.storys:
        st.session_state.storys[scene] = generate_story(
            room=title,
            action="Enter the scene",
            outcome=description,
            fallback=description,
        )
    st.write(st.session_state.storys[scene])

def show_player_info():
    """Show the player information in the sidebar."""
    st.sidebar.subheader(f"🧑 {st.session_state.player_name}")
    st.sidebar.write(f"❤️ Health: {st.session_state.health} / {st.session_state.max_health}")
    st.sidebar.write(f"🪙 Coins: {st.session_state.coins}")
    st.sidebar.write(f"🎒 Inventory: {', '.join(st.session_state.inventory)}")
    potion_count = st.session_state.inventory.count("Healing potion")
    st.sidebar.write(f"🧪 Healing potions: {potion_count}")
    if st.sidebar.button("Drink Healing Potion", disabled=potion_count == 0):
        use_potion()
        st.rerun()
    for item in st.session_state.inventory:
        if item in WEAPONS:
            st.sidebar.caption(f"⚔️ {item}: {WEAPONS[item]['damage']} damage")
    st.sidebar.caption(
        f"Room {st.session_state.room_number + 1}"
        f" of {len(st.session_state.rooms)}"
    )

if "game_started" not in st.session_state:
    st.session_state.game_started = False
if "coins" not in st.session_state:
    st.session_state.coins = 0
if "hunt_complete" not in st.session_state:
    st.session_state.hunt_complete = False
    st.session_state.hunt_result = ""
if "boar_complete" not in st.session_state:
    st.session_state.boar_complete = False
if "wolf_complete" not in st.session_state:
    st.session_state.wolf_complete = False
if "listened_to_rumours" not in st.session_state:
    st.session_state.listened_to_rumours = False


def get_current_room():
    """Use the room number to find the name of the current room."""
    return st.session_state.rooms[st.session_state.room_number]


st.set_page_config(page_title="Adventure", page_icon=":book:", layout="wide")
st.title("Adventurer's Road!", text_alignment="center")

if not st.session_state.game_started:
    st.subheader("Who are you?")
    st.write("Welcome to my Interactive Story! \n\n Select your choices and shape your adventure!")
    player_name = st.text_input("Enter Name")

    if st.button("Start Adventure"):
        if player_name.strip():
            start_game(player_name.strip())
            st.rerun()
        else:
            st.warning("Please enter your name first")
else:
    show_player_info()
    room = get_current_room()

    if room == "cave":
        show_narrated_scene(
            "cave",
            "Cave",
            "You wake in a dark cave with no memory of how you got there. You see an exit toward grassland plains and a chest.",
        )

        if not st.session_state.chest_searched:
            if st.button("Search the chest"):
                st.session_state.chest_loot = random.choice([
                    "Sword and Shield",
                    "Spear",
                    "Bow and arrows"
                ])
                st.session_state.inventory.append(st.session_state.chest_loot)
                st.session_state.chest_searched = True
        else:
            st.success(f"You found a: {st.session_state.chest_loot}")

        if st.button("Go to the exit of the cave"):
            st.session_state.room_number += 1
            st.rerun()
    elif room == "plains":
        show_narrated_scene(
            "plains",
            "Plains",
            "You leave the cave into a vast grassland. The sun shines over the tall grass and you spot some animals, a road leads toward a village.",
        )

        if "Bow and arrows" in st.session_state.inventory:
            if not st.session_state.hunt_complete:
                if st.button("Hunt the deer"):
                    st.session_state.hunt_complete = True
                    if random.randint(1, 100) <= 85:
                        st.session_state.hunt_result = "Deer"
                        st.session_state.inventory.append("Deer hide")
                    else:
                        st.session_state.hunt_result = "No animal"
                    st.rerun()
            elif st.session_state.hunt_result == "Deer":
                st.success("You hunted the deer and found Deer hide.")
            else:
                st.info("The deer escaped. You return empty-handed.")
     
        

        if "Spear" in st.session_state.inventory:
            st.write("A wild boar charges out of the long grass.")
            if not st.session_state.boar_complete:
                if st.button("Fight the boar with the spear"):
                    st.session_state.boar_complete = True
                    if random.randint(1, 100) <= 55:
                        st.session_state.inventory.append("Boar meat")
                        st.success("You defeated the boar and found Boar meat.")
                    else:
                        st.info("The boar broke away after the fight.")

                    if random.randint(1, 100) <= 50:
                        take_damage(random.randint(10, 20))
            else:
                st.caption("The boar encounter is complete.")

        if "Sword and Shield" in st.session_state.inventory:
            st.write("A wolf emerges onto the road.")
            if not st.session_state.wolf_complete:
                if st.button("Fight the wolf with sword and shield"):
                    st.session_state.wolf_complete = True
                    if random.randint(1, 100) <= 60:
                        st.session_state.inventory.append("Wolf pelt")
                        st.success("You defeated the wolf and found a Wolf pelt.")
                    else:
                        st.info("The wolf fled into the forest.")

                    if random.randint(1, 100) <= 60:
                        take_damage( random.randint(10, 25))
            else:
                st.caption("The wolf encounter is complete.")

        if st.button("Head towards the road"):
            st.session_state.room_number += 1
            st.rerun()    
    elif room == "village":
        show_narrated_scene(
            "village",
            "Village",
            "You arrive at a small village bustling with activity. Villagers go about their routines, with a shop and inn nearby.",
        )

        if st.button("Visit the inn"):
            st.session_state.room_number += 2
            st.rerun()
        
        if st.button("Visit the shop"):
            st.session_state.room_number += 1
            st.rerun()

        if st.session_state.listened_to_rumours:
            st.write("The innkeeper told you of a monster occupying a bridge nearby. You should be careful when you cross it.")
            if st.button("Continue to the bridge"):
                st.session_state.room_number += 3
                st.rerun()
    elif room == "inn":
        show_narrated_scene(
            "inn",
            "Village Inn",
            "You enter the village inn and are greeted by the innkeeper.",
        )
        if st.button("Rest for the night (10 coins)"):
            if st.session_state.coins >= 10:
                st.session_state.coins -= 10
                st.session_state.health = st.session_state.max_health
                st.success("You rested and restored your health to full.")
            else:
                st.warning("You do not have enough coins.")
        if st.button("Listen to rumours"):
            st.write("The innkeeper tells you of a monster occupying a bridge nearby.")
            st.session_state.listened_to_rumours = True
        if st.button("Leave the inn"):
            st.session_state.room_number -= 2
            st.rerun()
    elif room == "shop":
        show_narrated_scene(
            "shop",
            "Village Shop",
            "A merchant smiles at you from behind a crowded counter in the village shop.",
        )
        st.metric("Coins", st.session_state.coins)

        st.subheader("Buy")
        st.write(f"Healing potion: {ITEM_PRICES['Healing potion']} coins")
        if st.button("Buy Healing potion"):
            buy_potion()

        st.subheader("Sell")
        sellable_items = ["Deer hide", "Boar meat", "Wolf pelt"]
        for item_name in sellable_items:
            count = st.session_state.inventory.count(item_name)
            st.write(f"{item_name}: {ITEM_PRICES[item_name]} coins ({count} owned)")
            if st.button(f"Sell {item_name}", f"sell_{item_name}"):
                sell_item(item_name)
                st.rerun()

        if st.button("Leave the shop"):
            st.session_state.room_number -= 1
            st.rerun()

    elif room == "bridge":
        show_narrated_scene(
            "bridge",
            "The Bridge",
            "A troll blocks your path across the bridge.",
        )
        if st.session_state.result_type == "fail":
            show_room("Game Over", "You have been defeated by the troll. Would you like to play again?")
            if st.button("restart game"):
                start_game(st.session_state.player_name)
                st.rerun()
            st.stop()

        if not st.session_state.troll_started:
            if st.button("Fight the troll"):
                st.session_state.troll_started = True
                st.rerun()
        elif st.session_state.troll_health > 0:
            st.write(f"Troll health: {st.session_state.troll_health}/{st.session_state.troll_max_health}")
            if st.button("Attack the troll"):
                player_damge = player_attack_damage()
                st.session_state.troll_health = max(0, st.session_state.troll_health - player_damge)
                if st.session_state.troll_health > 0:
                    troll_turn()
                st.rerun()
        else:
            st.success("The troll is defeated. The bridge is clear!")
            if st.button("Cross the bridge"):
                st.session_state.room_number += 1
                st.rerun()
    elif room == "village2":
        show_narrated_scene(
            "village2",
            "CrossBridge Village",
            "You reach a village on the other side of the bridge and tell its people the way is clear.",
        )
        if st.button("Celebrate"):
            st.balloons()
            st.write("Congratualtions!!! You have completed the game. Thanks for playing!")
        st.write("Would you like to play again")
        if st.button("restart game"):
                start_game(st.session_state.player_name)
                st.rerun()
        st.stop()
