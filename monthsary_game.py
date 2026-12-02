import random
import streamlit as st

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="42 Months of Us ❤️", page_icon="💖", layout="centered"
)

# --- CUSTOM STYLING ---
st.markdown(
    """
    <style>
    .stApp {
        background-color: #fff0f5;
    }
    .grid-cell {
        font-size: 28px;
        text-align: center;
        padding: 10px;
        background-color: #ffffff;
        border-radius: 12px;
        border: 2px solid #ffb6c1;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        margin: 2px;
    }
    .title-text {
        text-align: center;
        color: #d63384;
        font-family: 'Comic Sans MS', cursive, sans-serif;
    }
    .sub-text {
        text-align: center;
        color: #6c757d;
        font-size: 16px;
    }
    .love-letter {
        background-color: #ffffff;
        padding: 25px;
        border-radius: 15px;
        border: 3px dashed #ff69b4;
        color: #333333;
        font-size: 17px;
        line-height: 1.6;
        box-shadow: 0 4px 12px rgba(214, 51, 132, 0.15);
    }
    </style>
""",
    unsafe_allow_html=True,
)

# --- GAME CONSTANTS ---
GRID_SIZE = 5
TARGET_HEARTS = 42  # 3 years & 6 months = 42 months!

MILESTONES = {
    6: "✨ 6 Months: Still getting to know each other's quirks!",
    12: "🎉 1 Year: Our very first anniversary milestone!",
    24: "🥂 2 Years: Growing stronger through every ups and downs!",
    36: "💍 3 Years: Three whole years of choosing each other every day!",
    42: "💖 3 Years & 6 Months: Right here, right now, and forever to go!",
}


# --- INITIALIZE SESSION STATE ---
def init_game():
    st.session_state.player_pos = [2, 2]  # Center of 5x5 grid
    st.session_state.hearts_collected = 0
    st.session_state.moves = 0
    st.session_state.game_won = False
    st.session_state.status_msg = (
        "Help Jovanne 👦🏻 collect 42 hearts 💖 for Princess 👸🏻!"
    )
    spawn_items()


def spawn_items():
    # Spawn 3 hearts and 2 "Overthinking/Tampo" clouds at random positions away from player
    all_coords = [
        [r, c]
        for r in range(GRID_SIZE)
        for c in range(GRID_SIZE)
        if [r, c] != st.session_state.player_pos
    ]
    random.shuffle(all_coords)
    st.session_state.hearts = all_coords[:3]
    st.session_state.obstacles = all_coords[3:5]


if "player_pos" not in st.session_state:
    init_game()


# --- MOVEMENT LOGIC ---
def move_player(dr, dc):
    if st.session_state.game_won:
        return

    new_r = max(0, min(GRID_SIZE - 1, st.session_state.player_pos[0] + dr))
    new_c = max(0, min(GRID_SIZE - 1, st.session_state.player_pos[1] + dc))
    new_pos = [new_r, new_c]

    st.session_state.player_pos = new_pos
    st.session_state.moves += 1

    # Check if hit obstacle
    if new_pos in st.session_state.obstacles:
        st.session_state.hearts_collected = max(
            0, st.session_state.hearts_collected - 1
        )
        st.session_state.status_msg = (
            "⛈️ Oh no! Hit a 'Tampo' cloud (-1 ❤️). Give Princess a hug!"
        )
        spawn_items()
        return

    # Check if collected heart
    if new_pos in st.session_state.hearts:
        # Give bonus hearts so the game doesn't take too long to finish
        bonus = random.choice([2, 3, 4])
        st.session_state.hearts_collected = min(
            TARGET_HEARTS, st.session_state.hearts_collected + bonus
        )
        st.session_state.status_msg = (
            f"💖 Caught +{bonus} months of love! Keep going!"
        )

        # Check milestones
        for m_val, m_text in MILESTONES.items():
            if st.session_state.hearts_collected >= m_val:
                st.session_state.latest_milestone = m_text

        if st.session_state.hearts_collected >= TARGET_HEARTS:
            st.session_state.game_won = True
            st.balloons()
        else:
            spawn_items()
    else:
        st.session_state.status_msg = "Searching for more love... 👣"


# --- UI HEADER ---
st.markdown(
    "<h1 class='title-text'>💖 Happy 3 Years & 6 Months! 💖</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p class='sub-text'><b>Jovanne & Princess</b> • 42 Months of Love Quest</p>",
    unsafe_allow_html=True,
)

# Progress Bar
progress = st.session_state.hearts_collected / TARGET_HEARTS
st.progress(progress)
col_stat1, col_stat2 = st.columns(2)
col_stat1.metric(
    "Months Unlocked",
    f"{st.session_state.hearts_collected} / {TARGET_HEARTS} Months",
)
col_stat2.metric("Steps Taken", f"{st.session_state.moves} steps")

st.info(st.session_state.status_msg)

if "latest_milestone" in st.session_state and not st.session_state.game_won:
    st.success(st.session_state.latest_milestone)

# --- GAME BOARD OR WIN SCREEN ---
if not st.session_state.game_won:
    # Render 5x5 Grid
    for r in range(GRID_SIZE):
        cols = st.columns(GRID_SIZE)
        for c in range(GRID_SIZE):
            pos = [r, c]
            if pos == st.session_state.player_pos:
                icon = "👦🏻"  # Jovanne
            elif pos in st.session_state.hearts:
                icon = "💖"  # Love / Months
            elif pos in st.session_state.obstacles:
                icon = "⛈️"  # Tampo / Stress
            elif r == 0 and c == 4:
                icon = "👸🏻"  # Princess cheering from the corner
            else:
                icon = "🌸"  # Path

            cols[c].markdown(
                f"<div class='grid-cell'>{icon}</div>", unsafe_allow_html=True
            )

    st.write("")
    # On-Screen Controller Pad (Works great on both PC and Mobile!)
    _, btn_up, _ = st.columns([1, 1, 1])
    btn_left, btn_down, btn_right = st.columns([1, 1, 1])

    with btn_up:
        if st.button("⬆️ UP", use_container_width=True):
            move_player(-1, 0)
            st.rerun()
    with btn_left:
        if st.button("⬅️ LEFT", use_container_width=True):
            move_player(0, -1)
            st.rerun()
    with btn_down:
        if st.button("⬇️ DOWN", use_container_width=True):
            move_player(1, 0)
            st.rerun()
    with btn_right:
        if st.button("➡️ RIGHT", use_container_width=True):
            move_player(0, 1)
            st.rerun()

else:
    # --- VICTORY LOVE LETTER ---
    st.balloons()
    st.markdown(
        """
    <div class='love-letter'>
        <h2 style='text-align:center; color:#d63384;'>💌 Happy 42nd Monthsary, My Love! 💌</h2>
        <p>Dear <b>Jovanne</b>,</p>
        <p>You made it through all <b>3 years and 6 months</b> (and survived the tampo clouds)! 
        Thank you for being my constant, my safe place, and my favorite teammate in life.</p>
        <p>Every single month with you has been my favorite chapter. Here's to more laughs, 
        more late-night talks, and many more years of us conquering everything together.</p>
        <p style='text-align:right;'>Forever yours,<br><b>Princess 👸🏻❤️</b></p>
    </div>
    """,
        unsafe_allow_html=True,
    )

    st.write("")
    if st.button("🔄 Play Again", use_container_width=True):
        init_game()
        st.rerun()