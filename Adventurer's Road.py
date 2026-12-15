import os
import streamlit as st
from dotenv import load_dotenv
from google import genai
if load_dotenv is not None:
    load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None
import random

def start_game(name):
    """Set the same starting values and five-room route as the final app."""
    st.session_state.game_started = True
    st.session_state.player_name = name
    st.session_state.health = 100
    st.session_state.max_health = 100
    st.session_state.inventory = []
    st.session_state.rooms = ["cave", "plains", "forest", "village",
        "shop", "bridge", "village2"]
    st.session_state.room_number = 0
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.session_state.action_complete = False
 
def show_room(title, description):
    """Display a room heading and its description."""
    st.header(title)
    st.write(description)
 

def show_player_info():
    """Show the player information in the sidebar."""
    st.sidebar.subheader(f"🧑 {st.session_state.player_name}")
    st.sidebar.write(f"❤️ Health: {st.session_state.health} / {st.session_state.max_health}")
    st.sidebar.write(f"🎒 Inventory: {', '.join(st.session_state.inventory)}")
    st.sidebar.caption(
        f"Room {st.session_state.room_number + 1}"
        f" of {len(st.session_state.rooms)}"
    )

if "game_started" not in st.session_state:
    st.session_state.game_started = False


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
        show_room("Cave", "You wake up in a dark cave, with no memory of how you got here.")
        st.write("You can see a light coming from the exit of the cave and a chest located in the corner. ")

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