#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Sep 10 14:56:01 2025

@author: sma
"""

import streamlit as st
import pandas as pd
import re

st.title("DS Gaming - Admin Activity")

# Datei-Upload
uploaded_file = st.file_uploader("Upload your Counter-Strike log file", type=["log", "txt"])

# Button zum Starten der Analyse
if uploaded_file is not None and st.button("Analyze"):
    # Read log file
    log_lines = uploaded_file.read().decode("utf-8", errors="ignore").splitlines()
    # Debug: show first few lines
    # st.text("\n".join(log_lines[:5]))

    # Collect admin actions
    admin_actions = {}

    # Regex patterns for admin actions
    action_patterns = {
        "kicked": r'"([^<]+)<\d+><STEAM_[^>]+><[^>]*>" kick',
        "banned": r'"([^<]+)<\d+><STEAM_[^>]+><[^>]*>" banned',
        "slapped": r'"([^<]+)<\d+><STEAM_[^>]+><[^>]*>" slap with',
        "slayed": r'"([^<]+)<\d+><STEAM_[^>]+><[^>]*>" slay',
    }

    # Regex for admin chat
    # admin_chat_pattern = r'\[adminchat.amxx\]\s*\((.+?)\)\s*:\s*"(.*)"'
    admin_chat_pattern = r'\[adminchat\.amxx\] Chat: "([^"]+)<\d+><[^>]+><>" tsay "(.*)"'

    # Parse log lines
    for line in log_lines:
        found = False
        for action, pattern in action_patterns.items():
            match = re.search(pattern, line)
            if match:
                admin = match.group(1).strip()
                if admin not in admin_actions:
                    admin_actions[admin] = {a: 0 for a in list(action_patterns.keys()) + ["whitechat"]}
                admin_actions[admin][action] += 1
                found = True
                break

        # Whitechat / Admin chat
        if not found:
            chat_match = re.search(admin_chat_pattern, line)
            if chat_match:
                admin = chat_match.group(1).strip()
                message = chat_match.group(2).strip()
                if admin not in admin_actions:
                    admin_actions[admin] = {a: 0 for a in list(action_patterns.keys()) + ["whitechat"]}
                if "message" not in admin_actions[admin]:
                    admin_actions[admin]["message"] = []
                admin_actions[admin]["whitechat"] += 1
                admin_actions[admin]["message"].append(message)

    # Create DataFrame
    if admin_actions:
        st.subheader("Whitechat Messages")
        with st.expander("Show Whitechat Messages", expanded=False):
            for admin, actions in admin_actions.items():
                if "message" in actions:
                    # Kompakte Darstellung mit kleinerer Schrift und weniger Abstand
                    messages_html = "<div style='font-size:12px; line-height:1.2em; margin-bottom:5px;'>"
                    for message in actions["message"]:
                        messages_html += f"<p><b>{admin}:</b> {message}</p>"
                    messages_html += "</div>"
                    st.markdown(messages_html, unsafe_allow_html=True)
        # Build DataFrame with only action counts, exclude 'message'
        df = pd.DataFrame({
            admin: {k: v for k, v in actions.items() if k != "message"}
            for admin, actions in admin_actions.items()
        }).T
        df.index.name = "Admin"

        st.subheader("Admin Activity Summary")
        st.dataframe(df)
    else:
        st.warning("No admin actions found in this log file.")

