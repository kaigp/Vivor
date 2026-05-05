#!/usr/bin/env python3
# Survivor.py
import random
import time
import numpy as np
from collections import OrderedDict
import pandas as pd
import re


def main():
    """ game format """
    # Define game format
    speed = 0.35  # 0 for quick game, 1 for paced reveal
    # Define cast and teams
    players = ["Alex", "Calder", "Carley", "Andy", "Ean", "Anna", "Katie", "Chris", "Ishaan",
               "Emily", "Alanah", "Unnas", "Akash", "Kai", "Sompurna", "Jonah", "Aiden", "Wil"]
    # Shuffle tribes
    random.shuffle(players)
    teams = ["Blue", "Yellow", "Green"]

    # Create pandas dataframe for vote tracking
    vote_record = pd.DataFrame(players, columns=['0'])
    # New row as DataFrame
    new_rows = pd.DataFrame([{'0': 'Episode:'},
                             {'0': 'Immunity:'},
                             {'0': 'Eliminated:'},
                             {'0': 'Vote Count:'},
                             {'0': f"{teams[0]} Idol:"},
                             {'0': f"{teams[1]} Idol:"},
                             {'0': f"{teams[2]} Idol:"}])
    vote_record = pd.concat([vote_record, new_rows], ignore_index=True)
    row_to_move = vote_record.loc[[19]]
    remaining = vote_record.drop(index=19)
    vote_record = pd.concat([row_to_move, remaining], ignore_index=True)
    row_to_move = vote_record.loc[[19]]
    remaining = vote_record.drop(index=19)
    vote_record = pd.concat([row_to_move, remaining], ignore_index=True)

    cast(players, teams)
    idol_list = []
    initiate_idols(teams, idol_list)
    print("Your Survivor: Python contestants are:")
    for player in players:
        time.sleep(2 * speed)
        print(f"{player.name}, playing on the {player.tribe} tribe")

    # Allow user to select player
    while True:
        choice = input("\nChoose your player from the list above: ")
        if choice.capitalize() in [player.name for player in players]:
            for player in players:
                if choice.capitalize() == player.name:
                    your_player = player
                    print(f"\n{your_player.name} selected!")
            break
        else:
            print("\nInvalid choice. Check your spelling and try again.")

    # Allow user to distribute skill points
    skill_points = 20
    print("\nYou are allotted 20 skill points to distribute across 4 categories: "
          "Strength, Strategy, Sociability, and Perceptiveness.\n")
    while True:
        try:
            strength_pts = int(input("\nHow many skill points will you allocate to strength (0-10): "))
            # If the input is successfully converted to an integer, exit the loop
            if strength_pts > skill_points:
                print(f"\nYou only have {skill_points} skill points left. Enter a smaller number.")
            elif (strength_pts > 10) | (strength_pts < 0):
                print(f"\nYou must enter a numeric value between 0-10.")
            else:
                skill_points -= strength_pts
                your_player.strength = strength_pts
                break
        except ValueError:
            print("\nInvalid choice. You must enter a numeric value between 0-10.")
    while True:
        try:
            strat_pts = int(input(f"\nYou have {skill_points} skill points remaining.\n"
                                  f"How many skill points will you allocate to strategy (0-10): "))
            # If the input is successfully converted to an integer, exit the loop
            if strat_pts > skill_points:
                print(f"\nYou only have {skill_points} skill points left. Enter a smaller number.")
            elif (strat_pts > 10) | (strat_pts < 0):
                print(f"\nYou must enter a numeric value between 0-10.")
            else:
                skill_points -= strat_pts
                your_player.strategic = strat_pts
                break
        except ValueError:
            print("\nInvalid choice. You must enter a numeric value between 0-10.")
    while True:
        try:
            social_pts = int(input(f"\nYou have {skill_points} skill points remaining.\n"
                                   f"How many skill points will you allocate to sociability (0-10): "))
            # If the input is successfully converted to an integer, exit the loop
            if social_pts > skill_points:
                print(f"\nYou only have {skill_points} skill points left. Enter a smaller number.")
            elif (social_pts > 10) | (social_pts < 0):
                print(f"\nYou must enter a numeric value between 0-10.")
            else:
                skill_points -= social_pts
                your_player.social = social_pts
                print(f"\nYou have {skill_points} skill points remaining.\n"
                      f"Your remaining skill points (up to 10) will be allocated to perceptiveness.")
                your_player.perceptive = skill_points if (skill_points < 11) else 10
                break
        except ValueError:
            print("\nInvalid choice. You must enter a numeric value between 0-10.")

    # Initialize relationships
    for player in players:
        for tribemate in players:
            if tribemate != player:
                player.relationships[tribemate] = 5
    # Initialize alliance list
    alliance_list = []
    # Set game stage
    stage = "teams"
    # Run game cycle until finale
    cycle(players, teams, stage, alliance_list, speed, your_player, idol_list, vote_record)
    # Activate finale now that < 3 players remain
    finale(players, speed, your_player, idol_list, vote_record)


def cast(players, teams):
    """ propagate a cast of contestants from list 'players' """
    split = int(len(players) / 2)

    for i, player in enumerate(players):
        # Distribute 25 skill points across 5 categories for NPCs
        l = random.randint(0, 10)
        so = random.randint(0, 10)
        if l + so > 10:
            x = 0
        else:
            x = 10 - (l + so)
        if l + so > 10:
            y = 20 - (l + so)
        else:
            y = 10
        stra = random.randint(x, y)
        stre = 20 - (l + so + stra)
        print(f"{l} + {so} + {stra} + {stre} = {l + so + stra + stre}")
        if i < split:
            players[i] = Contestant(player, loyalty=(10 - l), social=so, strategic=stra, strength=stre, perceptive=5,
                                    tribe=teams[0])
        else:
            players[i] = Contestant(player, loyalty=(10 - l), social=so, strategic=stra, strength=stre, perceptive=5,
                                    tribe=teams[1])


def initiate_idols(teams, idol_list):
    """ generate three idols and assign each a unique team from list 'teams' """

    for team in teams:
        idol_list.append(Idol(team_current=team, team_origin=team))
    for idol in idol_list:
        if idol.team_origin == teams[2]:
            idol.stop_hide = 5


def swap(players, teams, speed, idol_list):
    """ swap the teams """
    time.sleep(2 * speed)
    print(f"\n- - - - - - - - - - - - - - - - - - - - - - - - - - - - - -\n"
          f"The remaining players will now be randomly swapped into two new tribes.\n")
    # Pull a list of active players
    active_players = []
    for player in players:
        if player.status == "active":
            active_players.append(player)
    # Randomly split active players in half
    swap_team = random.sample(active_players, int(len(active_players) / 2))
    # Assign active players to new tribes
    for player in players:
        if player in swap_team:
            player.tribe = teams[0]
        elif player in active_players:
            player.tribe = teams[1]
    # Resolve swaps for idols
    for idol in idol_list:
        if idol.owner in active_players:
            idol.team_current = idol.owner.tribe
    # Announce new tribes
    for player in swap_team:
        time.sleep(2 * speed)
        print(f"{player.name} is on the {player.tribe} tribe.")
    for player in active_players:
        if player not in swap_team:
            time.sleep(2 * speed)
            print(f"{player.name} is on the {player.tribe} tribe.")


def merge(players, teams, speed, idol_list):
    """ change game stage to solo """
    time.sleep(2 * speed)
    print(f"\n- - - - - - - - - - - - - - - - - - - - - - - - - - - - - -\n"
          f"Both tribes will now merge as one tribe!\nThe following players have made the jury stage:")
    active_players = []
    for player in players:
        if player.status == "active":
            player.tribe = teams[2]
            active_players.append(player)
            print(f"{player.name}")
    # Resolve merge for idols
    for idol in idol_list:
        if idol.owner in active_players:
            idol.team_current = idol.owner.tribe


def finale(players, speed, your_player, idol_list, vote_record):
    """ activate finale """
    time.sleep(2 * speed)
    print(f"\n- - - - - - - - - - - - - - - - - - - - - - - - - - - - - -\n"
          f"Only 2 players remain! The jury will now cast their votes to crown a winner:\n")
    # Initialize dictionary of votes and vote tallies
    jury_votes = {}
    finalists = {}
    # Put finalists into vote tally dictionary
    for player in players:
        if player.status == "active":
            finalists[player] = 0
    # Put jury votes into dictionary of votes
    for player in players:
        if player.jury:
            if player == your_player:
                # Allow user to select player
                attendees = [option.name for option in finalists]
                time.sleep(2 * speed)
                print(f"These are your final two: {", ".join(attendees)}")
                while True:
                    time.sleep(2 * speed)
                    choice = input("\nChoose who you want to win: ")
                    if choice.capitalize() in attendees:
                        for option in finalists:
                            if choice.capitalize() == option.name:
                                jury_votes[player] = option
                        break
                    else:
                        print("\nInvalid choice. Check your spelling and try again.")
            else:
                # Calculate jury votes using player.juryvote method
                jury_votes[player] = player.juryvote(finalists)
    # Add vote tallies to 'finalists' dictionary
    for vote in jury_votes:
        finalists[jury_votes[vote]] += 1
    # Sort 'finalists' dictionary for vote reveal
    final_votes = sorted(finalists.items(), key=lambda item: item[1], reverse=True)
    # Reveal the final vote tally and winner
    sec_vote = False
    vote_reveal(final_votes, speed, idol_list, sec_vote)
    time.sleep(1 * speed)
    print(f"\nBy a vote of {final_votes[0][1]} to {final_votes[1][1]}, "
          f"the winner of 'Survivor: Python' is...\n\n{final_votes[0][0].name}!\n\n")
    vote_record.loc[vote_record['0'] == 'Vote Count:', 'Finale'] = f'({final_votes[0][1]}-{final_votes[1][1]})'
    vote_record.loc[vote_record['0'] == 'Eliminated:', 'Finale'] = final_votes[1][0].name
    vote_record.loc[vote_record['0'] == 'Immunity:', 'Finale'] = '-'
    vote_record.loc[vote_record['0'] == 'Episode:', 'Finale'] = 'Finale'
    vote_record.loc[vote_record['0'] == f'{final_votes[0][0].name}', 'Finale'] = f'WINNER'
    vote_record.loc[vote_record['0'] == f'{final_votes[1][0].name}', 'Finale'] = f'RUNNER-UP'
    # Reveal the jury votes
    for vote in jury_votes:
        time.sleep(2 * speed)
        print(f"{vote.name} voted for {jury_votes[vote].name}")
        vote_record.loc[vote_record['0'] == vote.name, 'Finale'] = jury_votes[vote].name

    # Arrange final dataframe
    row_list = vote_record.iloc[20].tolist()
    row_list.append(final_votes[0][0].name)
    row_list.reverse()
    row_list = [x for x in row_list if x not in ['Tie', 'Eliminated:']]
    rows_to_reorder = vote_record.iloc[2:20]
    rows_reordered = rows_to_reorder.set_index('0').loc[row_list].reset_index()
    vote_record = pd.concat([vote_record.iloc[[0, 1]], rows_reordered,
                             vote_record.iloc[[20, 21, 22, 23, 24]]], ignore_index=True)
    print(vote_record)

    # Provide option to export final dataframe
    while True:
        export_choice = input("\nExport final voting record? ('Yes' or 'No'): ")
        if export_choice.capitalize() in ["Yes", "Y", "YES", "yes"]:
            file_name = str(input("\nName your file: "))
            file_name = re.sub(r"\s+", "", file_name)
            vote_record.to_excel(f"C:/Users/kaigr/Downloads/{file_name}.xlsx", index=False, header=False)
            print(f"\nVoting record saved as: 'C:/Users/kaigr/Downloads/{file_name}.xlsx'")
            break
        if export_choice.capitalize() in ["No", "N", "NO", "no"]:
            print("\nVoting record not saved.")
            break
        else:
            print("\nInvalid choice. Please type 'Yes' or 'No'.")


def challenge(players, stage, teams, speed):
    """ calculate challenge outcome """
    team1_score = 0
    team2_score = 0
    team1_player_count = 0
    team2_player_count = 0
    leader = ("", 0)
    at_risk = ""
    # Team competition format
    if stage == "teams":
        for player in players:
            # Calculate team score by combining player scores
            if player.tribe == teams[0]:
                team1_score += player.compete_team()
                team1_player_count += 1
            elif player.tribe == teams[1]:
                team2_score += player.compete_team()
                team2_player_count += 1
        # Divide team scores by # of players
        team1_score = team1_score / team1_player_count
        team2_score = team2_score / team2_player_count
        print(f"{teams[0]}: {team1_score}")
        print(f"{teams[1]}: {team2_score}")
        # Compare team scores to determine at_risk team
        if team1_score >= team2_score:
            at_risk = teams[1]
            safe_team = teams[0]
        else:
            at_risk = teams[0]
            safe_team = teams[1]
        time.sleep(2 * speed)
        print(f"\n{at_risk} tribe has lost the challenge and will be attending tribal council tonight.")

        return [at_risk, safe_team]

    # Solo competition format for merge
    else:
        for player in players:
            # Only include players active at merge
            if player.tribe == teams[2]:
                # Calculate player score for competition
                team1_score = (5 + (0.4 * player.strength)) * random.uniform(0.5, 1.5)
                print(f"{player.name}: {team1_score}")
                # If they outscore previous player, they are the new leader
                if team1_score >= leader[1]:
                    leader = (player, team1_score)
                else:
                    continue
        # The leader at the end of the competition calculation is safe
        safe = leader[0]
        time.sleep(2 * speed)
        print(f"\n{safe.name} wins individual immunity!")

        return [at_risk, safe]


def planning(players, alliance_list, result, stage, speed, idol_list, your_player):
    announce_alliances = False
    # Simulate one cycle of events
    time.sleep(2 * speed)
    print(f"\nBack at camp, the following events occur:")
    events(players, alliance_list, speed, idol_list, your_player)

    # Determine alliance targets
    for alliance in alliance_list:
        if alliance.status:
            announce_alliances = True
    if announce_alliances:
        time.sleep(1 * speed)
        print("\nThe current alliances are:")
    # Determine alliance targets
    for alliance in alliance_list:
        if alliance.status:
            alliance.elimination_check(players)
            if alliance.status:
                alliance.calculate_target(players, result, stage)
                time.sleep(2 * speed)
                if your_player in alliance.members:
                    print(f"{alliance.name} consists of {list_names(alliance.get_member_names())}. "
                          f"They are targeting {alliance.target.name}.")
                elif your_player.perceptive >= random.choice(range(0, 10)):
                    print(f"{alliance.name} consists of {list_names(alliance.get_member_names())}. "
                          f"They are targeting {alliance.target.name}.")


def events(players, alliance_list, speed, idol_list, your_player):
    # Determine number of events
    num_of_events = random.choice(range(0, 4))
    # Determine number of shifts in relationship dynamics
    num_relat_shifts = random.choice(range(1, 8))
    # Create list of active players
    active_players = []
    for player in players:
        if player.status == "active":
            active_players.append(player)
    # Iterate relationship shifts to determine outcomes
    for shift in range(num_relat_shifts):
        shift_type = random.choice(["players bond", "players conflict"])
        # Randomly select a contestant in the game
        player1 = random.choice(active_players)
        # Randomly select a second contestant from the same tribe
        tribemates = []
        for player in active_players:
            if player.tribe == player1.tribe and player != player1:
                if shift_type == "players bond":
                    tribemates.extend([player] * (1 + player.social))
                else:
                    tribemates.extend([player] * (11 - player.social))
        player2 = random.choice(tribemates)

        if shift_type == "players bond":
            # Increase their relationship score
            time.sleep(2 * speed)
            if (your_player == player1) | (your_player == player2):
                print(f"{player1.name} and {player2.name} bond.")
            elif your_player.perceptive >= random.choice(range(0, 10)):
                print(f"{player1.name} and {player2.name} bond.")
            increase = random.choice(range(1, 5))
            player2.relationships[player1] += increase
            player1.relationships[player2] += increase
            # Ensure scores don't exceed 10
            if player2.relationships[player1] > 10:
                player2.relationships[player1] = 10
            if player1.relationships[player2] > 10:
                player1.relationships[player2] = 10

        elif shift_type == "players conflict":
            # Decrease their relationship score
            time.sleep(2 * speed)
            if (your_player == player1) | (your_player == player2):
                print(f"{player1.name} and {player2.name} struggle to get along.")
            elif your_player.perceptive >= random.choice(range(0, 10)):
                print(f"{player1.name} and {player2.name} struggle to get along.")
            decrease = random.choice(range(1, 5))
            player2.relationships[player1] -= decrease
            player1.relationships[player2] -= decrease
            # Ensure scores aren't negative
            if player2.relationships[player1] < 0:
                player2.relationships[player1] = 0
            if player1.relationships[player2] < 0:
                player1.relationships[player2] = 0

    # Determine if any idols should be found
    for idol in idol_list:
        if idol.hidden & random.choice(range(0, 2)) > 0:
            # Determine who is eligible to find the idol
            idol_hunters = []
            for player in active_players:
                if player.tribe == idol.team_origin:
                    idol_hunters.append(player)
            if len(idol_hunters) > 0:
                owner = random.choice(idol_hunters)
                idol.owner = owner
                idol.hidden = False
                time.sleep(2 * speed)
                if your_player == owner:
                    print(f"{owner.name} has found the {idol.team_origin} Tribe idol!")
                elif your_player.perceptive >= random.choice(range(0, 10)):
                    print(f"{owner.name} has found the {idol.team_origin} Tribe idol!")

    # Iterate events to determine outcomes
    for event in range(num_of_events):
        event_type = random.sample(["alliance forms", "alliance dissolves", "player injury"],
                                   counts=[12, 6, 2], k=1)[0]
        if event_type == "alliance forms":
            # Randomly select a contestant in the game
            player_z = random.choice(active_players)
            # Generate list of tribemates
            tribemates = OrderedDict()
            for player in active_players:
                if player.tribe == player_z.tribe and player != player_z:
                    tribemates.update({player: (player.strategic + 0.01)})
            # Check for 2-person tribes (alliances cannot form in these)
            if len(tribemates) > 2:
                # Randomly select alliance size & members
                alliance_size = random.choice(range(1, (len(tribemates))))
                probabilities = [(val / sum(tribemates.values())) for val in tribemates.values()]
                alliance_z = list(np.random.choice(list(tribemates.keys()), size=alliance_size,
                                                   replace=False, p=probabilities))
                alliance_z.append(player_z)
                # Generate alliance
                alliance_list.append(Alliance(f"Alliance {len(alliance_list) + 1}", alliance_z))
                time.sleep(2 * speed)
                if your_player in alliance_list[-1].members:
                    print(
                        f"{list_names(alliance_list[-1].get_member_names())} form a new alliance; {alliance_list[-1].name}.")
                elif your_player.perceptive >= random.choice(range(0, 10)):
                    print(
                        f"{list_names(alliance_list[-1].get_member_names())} form a new alliance; {alliance_list[-1].name}.")

        elif event_type == "alliance dissolves":
            # Create list of active alliances
            active_alliances = []
            for alliance in alliance_list:
                if alliance.status:
                    active_alliances.append(alliance)
            # Check if there are any alliances active
            if len(active_alliances):
                # Randomly select an alliance
                alliance_x = random.choice(active_alliances)
                # Dissolve alliance
                alliance_x.status = False
                time.sleep(2 * speed)
                if your_player in alliance_x.members:
                    print(f"{alliance_x.name}, consisting of {list_names(alliance_x.get_member_names())}, dissolves.")
                elif your_player.perceptive >= random.choice(range(0, 10)):
                    print(f"{alliance_x.name}, consisting of {list_names(alliance_x.get_member_names())}, dissolves.")

        elif event_type == "player injury":
            # Randomly select a contestant in the game
            player_x = random.choice(active_players)
            # Randomly determine severity of injury
            player_x.strength -= random.choice(range(1, 5))
            # Ensure strength score is not negative
            if player_x.strength < 0:
                player_x.strength = 0
            time.sleep(2 * speed)
            print(f"{player_x.name} sustains an injury.")


def tribal(players, stage, result, alliance_list, speed, your_player, idol_list, vote_record):
    """ eliminate one player from attending group """
    time.sleep(2 * speed)
    print(f"\n*  *  *  *  *  *  *  *  *  *  *  *  *  *  *  *  *  *  *  *  *"
          f"\nAt tribal council, the players cast their votes to eliminate one player from the tribe.")
    attending = {}
    tied = []
    revoting = []
    vote_counts = []
    neg_vote_counts = []
    dash = ""
    # Determine who is attending in team stage
    if stage == "teams":
        for player in players:
            if player.tribe == result[0]:
                attending[player] = 0
    # Determine who is attending in solo stage
    if stage == "solo":
        for player in players:
            if player.status == "active":
                attending[player] = 0
    # Announce if any players have an idol
    for idol in idol_list:
        if idol.owner in attending:
            time.sleep(2 * speed)
            if your_player == idol.owner:
                print(f"{idol.owner.name} has the {idol.team_origin} Tribe idol.")
            elif your_player.perceptive >= random.choice(range(6, 12)):
                print(f"{idol.owner.name} has the {idol.team_origin} Tribe idol.")
    # All players cast votes
    for player in attending:
        # Handle voting for interactive player
        if player == your_player:
            # Allow user to select player
            attendees = [option.name for option in attending]
            time.sleep(2 * speed)
            print(f"\nThe following players are vulnerable at tribal council: {", ".join(attendees)}")
            while True:
                time.sleep(1 * speed)
                choice = input("\nChoose who to vote out: ")
                if choice.capitalize() == your_player.name:
                    print("\nYou cannot vote for yourself.")
                elif stage == "solo" and choice.capitalize() == result[1].name:
                    print("\nThis player has immunity, you must choose someone else.")
                elif choice.capitalize() in attendees:
                    for option in attending:
                        if choice.capitalize() == option.name:
                            player.target = option
                    print("")
                    break
                else:
                    print("\nInvalid choice. Check your spelling and try again.")
        else:
            # Calculate player target
            player.target = player.vote(players, result, stage, alliance_list)
        # Add vote to target's tally
        attending[player.target] += 1
    # Resolve idol plays
    if not ((stage == "solo") & (len(attending) < 5)):
        time.sleep(2 * speed)
        print("\nIf anyone has a hidden immunity idol and you would like to play it,"
              "now would be the time to do so...")
    saveable = list(attending.keys())
    if result[1] in saveable:
        # Cant save player with Individual Immunity
        saveable.remove(result[1])
    for idol in idol_list:
        if idol.owner in attending:
            # Handle voting for interactive player
            if idol.owner == your_player:
                # Allow user to select player
                attendees = [option.name for option in attending]
                saveable_names = [option.name for option in saveable]
                while True:
                    time.sleep(1 * speed)
                    choice = input("\nPlay your idol?: ")
                    if choice.capitalize() not in ['Yes', 'No']:
                        print("\nPlease choose 'Yes' or 'No'.")
                    elif choice.capitalize() == 'No':
                        break
                    else:
                        while True:
                            choice = input("\nChoose who to save: ")
                            if stage == "solo" and choice.capitalize() == result[1].name:
                                print("\nThis player already has immunity, you must choose someone else.")
                            elif choice.capitalize() in attendees and choice.capitalize() not in saveable_names:
                                print("\nAn idol has already been played on this player, you must choose someone else.")
                            elif choice.capitalize() in attendees:
                                for option in attending:
                                    if choice.capitalize() == option.name:
                                        idol.saved = option
                                # Prevent multiple idols played on one player
                                saveable.remove(idol.saved)
                                print(f"{idol.owner.name} plays the {idol.team_origin} "
                                      f"Tribe idol on {idol.saved.name}.")
                                break
                            else:
                                print("\nInvalid choice. Check your spelling and try again.")
                        break
            else:
                idol_logic(idol, attending, result, saveable, stage, alliance_list)
                if idol.saved:
                    time.sleep(2 * speed)
                    print(f"{idol.owner.name} plays the {idol.team_origin} Tribe idol on {idol.saved.name}.")
                    saveable.remove(idol.saved)
    # Sort attending by vote tally
    votes = sorted(attending.items(), key=lambda item: item[1], reverse=True)
    # Remove negated votes
    for idol in idol_list:
        if idol.saved:
            # Record number of negated votes
            idol.negated = (idol.saved, attending[idol.saved])
            votes.remove(idol.negated)
            votes.append((idol.negated[0], 0))
            neg_vote_counts.append(str(idol.negated[1]) + "*")
            dash = "-"
    for count in votes:
        if count[1] > 0:
            vote_counts.append(str(count[1]))
    # Reveal vote count
    time.sleep(1 * speed)
    print("\nThe votes are read out anonymously:")
    sec_vote = False
    vote_reveal(votes, speed, idol_list, sec_vote)
    # Create a new column in vote record dataframe
    target_col = vote_record.columns[-1]
    new_col = str(int(target_col) + 1)
    vote_record[new_col] = pd.NA
    # Track idol possession
    for idol in idol_list:
        if not idol.owner:
            if idol.rehide:
                if idol.stop_hide == 5:
                    if stage == "solo":
                        vote_record.loc[vote_record['0'] == f"{idol.team_origin} Idol:", new_col] = "Hidden"
                else:
                    vote_record.loc[vote_record['0'] == f"{idol.team_origin} Idol:", new_col] = "Hidden"
        else:
            vote_record.loc[vote_record['0'] == f"{idol.team_origin} Idol:", new_col] = f"{idol.owner.name}"
    # If someone has the most votes, they are eliminated
    if votes[0][1] != votes[1][1]:
        eliminated = votes[0][0]
        time.sleep(1 * speed)
        print(f"\nBy a vote of {'-'.join(vote_counts)}{dash}{'-'.join(neg_vote_counts)}..."
              f"\n{votes[0][0].name} is eliminated.\n")
        vote_record.loc[vote_record['0'] == 'Eliminated:', new_col] = f'{votes[0][0].name}'
        vote_record.loc[vote_record['0'] == 'Vote Count:', new_col] = \
            f'({'-'.join(vote_counts)}{dash}{'-'.join(neg_vote_counts)})'
        # Announce votes
        for player in attending:
            print(f"{player.name} voted for {player.target.name}.")
            vote_record.loc[vote_record['0'] == player.name, new_col] = player.target.name
        for idol in idol_list:
            if idol.saved:
                vote_record[new_col] = vote_record[new_col].replace(idol.saved.name, f'{idol.saved.name}*')
                vote_record.loc[vote_record['0'] == f"{idol.team_origin} Idol:", new_col] = f"{idol.owner.name}*"

    # Tiebreak scenarios
    else:
        time.sleep(1 * speed)
        if len(vote_counts) == 0:
            vote_cnts = "0"
        else:
            vote_cnts = '-'.join(vote_counts)
        print(f"\nBy a vote of {vote_cnts}{dash}{'-'.join(neg_vote_counts)}, there is a tie.")
        vote_record.loc[vote_record['0'] == 'Eliminated:', new_col] = 'Tie'
        vote_record.loc[vote_record['0'] == 'Vote Count:', new_col] = f'({vote_cnts}{dash}{'-'.join(neg_vote_counts)})'
        # Announce votes
        for player in attending:
            print(f"{player.name} voted for {player.target.name}.")
            vote_record.loc[vote_record['0'] == player.name, new_col] = player.target.name
        for idol in idol_list:
            if idol.saved:
                vote_record[new_col] = vote_record[new_col].replace(idol.saved.name, f'{idol.saved.name}*')
        # Determine number of votes to tie
        tie_value = votes[0][1]
        for tally in votes:
            # Add tied players to "tied" group
            if tally[1] == tie_value:
                tied.append(tally[0])
            # Add non-tied voting players to "revoting" group
            else:
                revoting.append(tally[0])
        # Ensure idol-saved players are safe
        for idol in idol_list:
            if idol.saved in tied:
                tied.remove(idol.saved)
                revoting.append(idol.saved)
        # Ensure immunity winner is safe
        if result[1] in tied:
            tied.remove(result[1])
            revoting.append(result[1])
        # If everyone is tied
        if not revoting and len(tied) != 2:
            # Create a new column in vote record dataframe
            target_col = vote_record.columns[-1]
            new_col = str(int(target_col) + 1)
            vote_record[new_col] = pd.NA
            # Player loses rock-draw tiebreaker
            time.sleep(1 * speed)
            print(f"The following players will draw rocks to break the tie: {list_names(tied)}.")
            eliminated = random.choice(tied)
            time.sleep(2 * speed)
            print(f"{eliminated.name} was eliminated by the rock-draw tiebreaker.")
            vote_record.loc[vote_record['0'] == 'Eliminated:', new_col] = f'{eliminated.name}'
            vote_record.loc[vote_record['0'] == 'Vote Count:', new_col] = f'(rock draw)'
            for player in tied:
                vote_record.loc[vote_record['0'] == player.name, new_col] = "yellow rock"
            vote_record.loc[vote_record['0'] == eliminated.name, new_col] = "purple rock"
        # If tie at final 4 or team is decimated
        elif (len(tied) == 2 == len(revoting) and stage == "solo") | (len(tied) == 2 and not revoting):
            # Create a new column in vote record dataframe
            target_col = vote_record.columns[-1]
            new_col = str(int(target_col) + 1)
            vote_record[new_col] = pd.NA
            # Player loses fire-making tiebreaker
            time.sleep(1 * speed)
            print(f"The following players will compete in a fire-making tiebreaker: {list_names(tied)}.")
            eliminated = random.choice(tied)
            time.sleep(2 * speed)
            print(f"{eliminated.name} lost the fire-making tiebreaker.")
            vote_record.loc[vote_record['0'] == 'Eliminated:', new_col] = f'{eliminated.name}'
            vote_record.loc[vote_record['0'] == 'Vote Count:', new_col] = f'(fire-making)'
            for player in tied:
                vote_record.loc[vote_record['0'] == player.name, new_col] = "made fire"
            vote_record.loc[vote_record['0'] == eliminated.name, new_col] = "lost fire"
        # If only one person is eligible for elimination
        elif len(tied) == 1:
            # Create a new column in vote record dataframe
            target_col = vote_record.columns[-1]
            new_col = str(int(target_col) + 1)
            vote_record[new_col] = pd.NA
            # Player is Cirie'd
            time.sleep(1 * speed)
            print(f"Everyone has immunity except: {list_names(tied)}.")
            eliminated = tied[0]
            time.sleep(2 * speed)
            print(f"{eliminated.name} was eliminated by default.")
            vote_record.loc[vote_record['0'] == 'Eliminated:', new_col] = f'{eliminated.name}'
            vote_record.loc[vote_record['0'] == 'Vote Count:', new_col] = f"(Cirie'd)"
            vote_record.loc[vote_record['0'] == eliminated.name, new_col] = "Cirie'd"
        else:
            eliminated = revote(tied, revoting, result, alliance_list, players, speed, your_player, idol_list, vote_record, stage)
    # Eliminate the losing player
    eliminate(players, eliminated, stage, idol_list, your_player)


def idol_logic(idol, attending, result, saveable, stage, alliance_list):
    # Play idol at final 5 (always)
    if stage == "solo" and len(attending) == 5:
        # Play idol on self if not immune
        if idol.owner in saveable:
            idol.saved = idol.owner
        # Play idol on closest relationship if self immune
        else:
            idol.saved = best_relationship(idol.owner, saveable)
    # Play idol on self if tribe is decimated (always)
    elif len(attending) == 2 and idol.owner in saveable:
        idol.saved = idol.owner
    # Handle additional circumstances
    elif idol.owner in saveable:
        # Play idol on strong relationship if targeted by alliance (usually)
        bestie = best_relationship(idol.owner, saveable)
        if random.choice(range(1, 11)) > 3:
            if idol.owner.relationships[bestie] > 6:
                for alliance in alliance_list:
                    if idol.owner in alliance.members and alliance.target == bestie:
                        idol.saved = bestie
                        break
        # Play idol on self if targeted by own alliance (always)
        for alliance in alliance_list:
            if idol.owner in alliance.members and alliance.target == idol.owner:
                idol.saved = idol.owner
                break
        # Play idol on self if most relationships are poor (usually)
        if random.choice(range(1, 11)) > 3:
            filtered_scores = {player: relat for player, relat in idol.owner.relationships.items() if
                               player in attending}
            if filtered_scores:
                avg = sum(filtered_scores.values()) / len(filtered_scores)
            if avg < 4.5:
                idol.saved = idol.owner
    else:
        # Play idol on strong relationship if targeted by alliance (usually)
        bestie = best_relationship(idol.owner, saveable)
        if random.choice(range(1, 11)) > 3:
            if idol.owner.relationships[bestie] > 6:
                for alliance in alliance_list:
                    if idol.owner in alliance.members and alliance.target == bestie:
                        idol.saved = bestie
                        break


def best_relationship(player, saveable):
    """ Determine the most positive relationship for the given player """
    # Sort relationships highest to lowest
    relationships_sorted = sorted(player.relationships.items(), key=lambda item: item[1], reverse=True)
    # Remove players who are not saveable
    relationships_sorted = [relat for relat in relationships_sorted if relat[0] in saveable]
    # If one relationship is strongest select this relationship
    if relationships_sorted[0][1] != relationships_sorted[1][1]:
        bestie = relationships_sorted[0][0]
    # Else randomize the strongest relationships
    else:
        tied_relat = []
        tie_value = relationships_sorted[0][1]
        # Select only relationships tied for strongest
        for relat in relationships_sorted:
            if relat[1] == tie_value:
                tied_relat.append(relat[0])
        # Random choice of strongest relationship
        bestie = random.choice(tied_relat)

    return bestie


def revote(tied, revoting, result, alliance_list, players, speed, your_player, idol_list, vote_record, stage):
    vulnerable = {}
    vote_counts = []
    time.sleep(1 * speed)
    print(f"The following players are tied and will not revote: {list_names(tied)}."
          f"\nThe following players will revote between the tied players: {list_names(revoting)}.")
    time.sleep(1 * speed)
    # Create a new column in vote record dataframe
    target_col = vote_record.columns[-1]
    new_col = str(int(target_col) + 1)
    vote_record[new_col] = pd.NA
    # Track idol possession
    for idol in idol_list:
        if not idol.owner:
            if idol.rehide:
                if idol.stop_hide == 5:
                    if stage == "solo":
                        vote_record.loc[vote_record['0'] == f"{idol.team_origin} Idol:", new_col] = "Hidden"
                else:
                    vote_record.loc[vote_record['0'] == f"{idol.team_origin} Idol:", new_col] = "Hidden"
        else:
            vote_record.loc[vote_record['0'] == f"{idol.team_origin} Idol:", new_col] = f"{idol.owner.name}"
    # Make the tied players vulnerable
    for player in tied:
        vulnerable[player] = 0
    # Revoting players cast votes
    for player in revoting:
        if player == your_player:
            # Allow user to select player
            attendees = [option.name for option in tied]
            print(f"The following players are vulnerable: {", ".join(attendees)}")
            while True:
                choice = input("\nChoose who to vote out: ")
                if choice.capitalize() == your_player.name:
                    print("\nYou cannot vote for yourself.")
                elif choice.capitalize() in attendees:
                    for option in tied:
                        if choice.capitalize() == option.name:
                            player.target = option
                    break
                else:
                    print("\nInvalid choice. Check your spelling and try again.")
        else:
            # Calculate player target
            player.target = player.revote(tied, alliance_list, players)
        # Add vote to target's tally
        vulnerable[player.target] += 1
    # Sort vulnerable by vote tally
    votes = sorted(vulnerable.items(), key=lambda item: item[1], reverse=True)
    for count in votes:
        vote_counts.append(str(count[1]))
    # Reveal vote count
    sec_vote = True
    vote_reveal(votes, speed, idol_list, sec_vote)
    # If someone has the most votes, they are eliminated
    if votes[0][1] != votes[1][1]:
        eliminated = votes[0][0]
        time.sleep(2 * speed)
        print(f"\nBy a vote of {'-'.join(vote_counts)}..."
              f"\n{votes[0][0].name} is eliminated.")
        vote_record.loc[vote_record['0'] == 'Eliminated:', new_col] = f'{votes[0][0].name}'
        vote_record.loc[vote_record['0'] == 'Vote Count:', new_col] = f'({'-'.join(vote_counts)})'
        for player in revoting:
            print(f"{player.name} voted for {player.target.name}.")
            vote_record.loc[vote_record['0'] == player.name, new_col] = player.target.name
    # If there is a tie
    else:
        time.sleep(1 * speed)
        print(f"\nBy a vote of {'-'.join(vote_counts)}, there is another tie.")
        vote_record.loc[vote_record['0'] == 'Eliminated:', new_col] = 'Tie'
        vote_record.loc[vote_record['0'] == 'Vote Count:', new_col] = f'({'-'.join(vote_counts)})'
        for player in revoting:
            print(f"{player.name} voted for {player.target.name}.")
            vote_record.loc[vote_record['0'] == player.name, new_col] = player.target.name
        time.sleep(2 * speed)
        tie_value = votes[0][1]
        drawing_rocks = []
        firemaker = []
        # Create a new column in vote record dataframe
        target_col = vote_record.columns[-1]
        new_col = str(int(target_col) + 1)
        vote_record[new_col] = pd.NA
        # Track idol possession
        for idol in idol_list:
            if not idol.owner:
                if idol.rehide:
                    if idol.stop_hide == 5:
                        if stage == "solo":
                            vote_record.loc[vote_record['0'] == f"{idol.team_origin} Idol:", new_col] = "Hidden"
                    else:
                        vote_record.loc[vote_record['0'] == f"{idol.team_origin} Idol:", new_col] = "Hidden"
            else:
                vote_record.loc[vote_record['0'] == f"{idol.team_origin} Idol:", new_col] = f"{idol.owner.name}"
        # Vulnerable players not in the tie will draw rocks
        for tally in votes:
            if tally[1] != tie_value:
                drawing_rocks.append(tally[0])
            else:
                firemaker.append(tally[0])
        # Players who voted (excluding challenge winner) will draw rocks
        for player in revoting:
            if player not in result:
                drawing_rocks.append(player)
        for idol in idol_list:
            if idol.saved in drawing_rocks:
                drawing_rocks.remove(idol.saved)
        time.sleep(2 * speed)
        if len(drawing_rocks) > 0:
            # Player loses rock-draw tiebreaker
            print(f"The following players are no longer safe, "
                  f"and will draw rocks to determine who is eliminated: {list_names(drawing_rocks)}.")
            eliminated = random.choice(drawing_rocks)
            time.sleep(2 * speed)
            print(f"{eliminated.name} was eliminated by the rock-draw.")
            vote_record.loc[vote_record['0'] == 'Eliminated:', new_col] = f'{eliminated.name}'
            vote_record.loc[vote_record['0'] == 'Vote Count:', new_col] = f'(rock draw)'
            for player in drawing_rocks:
                vote_record.loc[vote_record['0'] == player.name, new_col] = "yellow rock"
            vote_record.loc[vote_record['0'] == eliminated.name, new_col] = "purple rock"
        else:
            # Player loses fire-making tiebreaker
            print(f"The following players will compete in a fire-making tiebreaker: {list_names(firemaker)}.")
            eliminated = random.choice(firemaker)
            time.sleep(2 * speed)
            print(f"{eliminated.name} lost the fire-making tiebreaker.")
            vote_record.loc[vote_record['0'] == 'Eliminated:', new_col] = f'{eliminated.name}'
            vote_record.loc[vote_record['0'] == 'Vote Count:', new_col] = f'(fire-making)'
            for player in firemaker:
                vote_record.loc[vote_record['0'] == player.name, new_col] = "made fire"
            vote_record.loc[vote_record['0'] == eliminated.name, new_col] = "lost fire"

    return eliminated


def eliminate(players, eliminated, stage, idol_list, your_player):
    """ Set eliminated player's status, add to jury as needed """
    for player in players:
        # Identify most recently eliminated player
        if player == eliminated:
            # Update their tribe and status designations
            player.tribe = False
            player.status = "eliminated"
            # Assign player to jury if in solo stage
            if stage == "solo":
                player.jury = True
            # Change perceptiveness to spectate
            if player == your_player:
                player.perceptive = 30
            # Rehide spent idols and any idols they are the owner of
            for idol in idol_list:
                if (idol.owner == player) | (idol.saved != False):
                    idol.owner = False
                    idol.team_current = idol.team_origin
                    idol.saved = False
                    if idol.rehide:
                        idol.hidden = True


def cycle(players, teams, stage, alliance_list, speed, your_player, idol_list, vote_record):
    """ play cycle logic """
    # Run function until finale activated
    endgame = False
    swapped = False
    ep = 0
    vote_record.loc[0] = vote_record.loc[0].fillna(f"Episode {ep}")

    while not endgame:
        # Check number of players active
        player_count = 0
        for player in players:
            if player.status == "active":
                player_count += 1
            else:
                continue

        # Check for merge
        if player_count == 9:
            # Call 'Merge' function
            merge(players, teams, speed, idol_list)
            stage = "solo"

        # Check for decimated tribes / Swap
        dec_check_t1 = -1
        dec_check_t2 = -1
        if stage != "solo":
            # Get list of active players
            active_players = []
            for player in players:
                if player.status == "active":
                    active_players.append(player)
            # Tabulate tribe status of active players
            for player in active_players:
                if player.tribe == teams[0]:
                    dec_check_t1 += 1
                elif player.tribe == teams[1]:
                    dec_check_t2 += 1
            if (dec_check_t1 < 1) | (dec_check_t2 < 1):
                # Call 'Swap' function if a tribe is decimated
                swap(players, teams, speed, idol_list)
                swapped = True
            if (14 >= player_count >= 12) & (swapped == False):
                # Determine if season will include a swap
                if random.choice(range(1, 5)) > 3:  # 1/4 chance of swap * 3 swapportunities = 3/4 chance of swap
                    # Call 'Swap' function
                    swap(players, teams, speed, idol_list)
                    swapped = True

        # Handle idols
        target_col = vote_record.columns[-1]
        for idol in idol_list:
            # Stop rehiding pre-merge idols
            if idol.stop_hide > player_count:
                idol.rehide = False
            # Cancel all idols after F5
            if player_count < 5:
                idol.hidden = False
                idol.owner = False
                idol.rehide = False

        # Check for endgame
        if player_count < 3:
            # Activate finale
            endgame = True
        else:
            time.sleep(2 * speed)
            print(f"\n- - - - - - - - - - - - - - - - - - - - - - - - - - - - - -"
                  f"\n{player_count} players remain! Who will be voted out tonight?")
            # Run 'Challenge' function
            result = challenge(players, stage, teams, speed)
            # Run 'Planning' function
            planning(players, alliance_list, result, stage, speed, idol_list, your_player)
            # Run 'Tribal' function
            tribal(players, stage, result, alliance_list, speed, your_player, idol_list, vote_record)
            # Add episode number
            ep += 1
            vote_record.loc[0] = vote_record.loc[0].fillna(f"Episode {ep}")
            # Update 'Immunity' row of voting record dataframe
            if stage != "solo":
                vote_record.loc[1] = vote_record.loc[1].fillna(result[1])
            else:
                vote_record.loc[1] = vote_record.loc[1].fillna(result[1].name)


def list_names(player_list):
    """ Takes in a list of string or Contestant objects and returns their names in a formatted string """
    names = []
    # Get contestant names
    for contestant in player_list:
        if type(contestant) == Contestant:
            names.append(contestant.name)
        else:
            names.append(contestant)

    if len(names) > 2:
        # Add all names except last with comma-space delimiter
        formatted_names = ", ".join(names[0:-1])
        # Add final name with comma-space-and-space delimiter
        formatted_names += f", and {names[-1]}"
    elif len(names) == 2:
        # Add all names except last with space-and-space delimiter
        formatted_names = " and ".join(names)
    else:
        # Return just the name
        formatted_names = names[0]

    return formatted_names


def vote_reveal(votes, speed, idol_list, sec_vote):
    """Takes in a dictionary of contestants and their votes against,
    organizes the anonymous vote reveal preserving death-blow votes to the end"""

    # Calculate number of death-blow votes
    num_votes_hold = votes[0][1] - votes[1][1]
    # Create a list of all votes that were cast
    vote_reading = list()
    for i in range(0, len(votes)):
        vote_reading.extend([votes[i][0].name] * votes[i][1])  # person voted * number of votes they received
    # Remove first items from list equal to number of death-blow votes
    vote_reading = vote_reading[num_votes_hold:]
    # Read out negated votes
    if not sec_vote:
        for idol in idol_list:
            if idol.saved:
                for i in range(0, idol.negated[1]):
                    time.sleep(2 * speed)
                    print(f"{idol.negated[0].name} - *does not count*")
    # Randomly read out votes
    random.shuffle(vote_reading)
    for i in range(0, len(vote_reading)):
        time.sleep(2 * speed)
        print(vote_reading[i])
    # Read out death-blow votes
    for i in range(0, num_votes_hold):
        time.sleep(2 * speed)
        print(votes[0][0].name)


# Object Classes
class Contestant:
    """ NPC characters in the game """

    def __init__(self, name, loyalty, social, strategic, strength, perceptive, tribe):
        self.name = name
        self.loyalty = int(loyalty)  # Not implemented yet: modify likelihood of voting w/ alliance
        self.social = int(social)  # Modifies relationship shifts & alliance target influence
        self.strategic = int(
            strategic)  # Modifies likelihood of inclusion in an alliance (TODO: needs additional dimension?)
        self.strength = int(strength)  # Modifies likelihood of winning a challenge (TODO: tiebreakers)
        self.perceptive = int(perceptive)  # Modifies amount of information printed to the command line
        self.tribe = tribe
        self.status = "active"
        self.jury = False
        self.relationships = {}
        self.target = ""

    def vote(self, players, result, stage, alliance_list):
        """ Calculates the contestant's vote target """
        # Initialize targets list
        targets_list = []

        # Add alliance targets
        for alliance in alliance_list:
            if self in alliance.members and alliance.status:
                targets_list.append(alliance.target)
        # Remove alliance target if target is self
        if self in targets_list:
            targets_list = list(filter(lambda x: x != self, targets_list))

        # Add personal target
        # Sort potential targets by relationship score (low to high)
        indv_targets = sorted(self.relationships.items(), key=lambda item: item[1])
        # Remove non-vulnerable options
        for player in players:
            if (stage == "teams" and player.tribe != result[0]) \
                    or (stage == "solo" and (player.status == "eliminated" or player == result[1])):
                indv_targets = list(filter(lambda x: x[0] != player, indv_targets))
        # Set target to lowest score
        if len(indv_targets) > 2 and (indv_targets[0][1] != indv_targets[1][1]):
            targets_list.append(indv_targets[0][0])
        # Tiebreak scenario
        else:
            random_target = []
            # Randomly select a target from tied options
            for name in indv_targets:
                if name[1] == indv_targets[0][1]:
                    random_target.append(name[0])
            targets_list.append(random.choice(random_target))

        # Randomly select individual target
        return random.choice(targets_list)

    def revote(self, tied, alliance_list, players):
        """ Calculates the contestant's revote target """
        # Initialize targets list
        targets_list = []

        # Add alliance targets
        for alliance in alliance_list:
            if self in alliance.members and alliance.status and alliance.target in tied:
                targets_list.append(alliance.target)

        # Add personal target
        # Sort potential targets by relationship score (low to high)
        indv_targets = sorted(self.relationships.items(), key=lambda item: item[1])
        # Remove non-vulnerable options
        for player in players:
            if player not in tied:
                indv_targets = list(filter(lambda x: x[0] != player, indv_targets))

        # Set target to lowest score
        if indv_targets[0][1] != indv_targets[1][1]:
            targets_list.append(indv_targets[0][0])
        # Tiebreak scenario
        else:
            random_target = []
            # Randomly select a target from tied options
            for name in indv_targets:
                if name[1] == indv_targets[0][1]:
                    random_target.append(name[0])
            targets_list.append(random.choice(random_target))

        # Randomly select individual target
        return random.choice(targets_list)

    def juryvote(self, finalists):
        """ Calculates the contestant's vote for winner """
        # Create a list of the finalists
        final2 = list(finalists.keys())
        # Determine vote based on which relationship score is higher
        if self.relationships[final2[0]] < self.relationships[final2[1]]:
            vote = final2[1]
        elif self.relationships[final2[0]] > self.relationships[final2[1]]:
            vote = final2[0]
        # If scores are equal, vote randomly
        else:
            vote = random.choice(final2)

        # Return the vote
        return vote

    def compete_team(self):
        """ Calculates the contestant's contribution in team challenges """

        return (5 + (0.6 * self.strength) + (0.4 * self.social)) * random.uniform(0.6, 1.3)


class Alliance:
    """ Groups of Contestants used to calculate targets"""

    def __init__(self, name, members):
        self.name = name
        self.members = members
        self.member_names = []
        self.target = False
        self.status = True

    def get_member_names(self):
        """ Gets list of alliance members """
        self.member_names = []
        for player in self.members:
            self.member_names.append(player.name)

        return self.member_names

    def elimination_check(self, players):
        """ Removes eliminated players from alliance, resets exhausted alliances"""
        # Remove eliminated players from the alliance
        for player in players:
            if player in self.members and player.status == "eliminated":
                self.members.remove(player)
        if len(self.members) <= 1:
            self.status = False

    def calculate_target(self, players, result, stage):
        """ Calculates alliance target and score """
        if self.status:
            # Initialize an alliance dictionary
            alliance_dict = {}
            for player in players:
                alliance_dict[player] = 0
            # Propagate the dictionary with cumulative relationship scores across alliance members
            influence_factor = 0.001
            for player in self.members:
                # Factor in social skill (influence over alliance)
                for i in player.relationships:
                    alliance_dict[i] += player.relationships[i] * player.social
                    influence_factor += player.social
            # Average scores by number of alliance members
            for key in alliance_dict:
                alliance_dict[key] = alliance_dict[key] / influence_factor
            for player in self.members:
                # Decrease the odds of an alliance targeting their own alliance member
                alliance_dict[player] += 20
            # Remove non-vulnerable options
            for player in players:
                if (stage == "teams" and player.tribe != result[0]) \
                        or (stage == "solo" and (player.status == "eliminated" or player == result[1])):
                    del alliance_dict[player]
            # Sort remaining target options by score (low to high)
            targets = sorted(alliance_dict.items(), key=lambda item: item[1])
            # Set alliance target to the lowest score
            if targets[0][1] != targets[1][1]:
                self.target = targets[0][0]
            # Tiebreak scenario
            else:
                random_target = []
                # Randomly select a target from tied options
                for name in targets:
                    if name[1] == targets[0][1]:
                        random_target.append(name[0])
                self.target = random.choice(random_target)
        else:
            self.target = False


class Idol:
    """ Hidden immunity idols """

    def __init__(self, team_current, team_origin):
        self.team_current = team_current
        self.team_origin = team_origin  # Where idol is hidden and rehidden
        self.hidden = True  # False when found or when self.rehide = False
        self.rehide = True  # False when expiration point has passed
        self.stop_hide = 10  # F10 or F5
        self.owner = False  # Player who has the idol, only relevant when hidden = False & rehide = True
        self.saved = False  # Player who the idol is being played on (hidden = False and owner in attending)
        self.negated = ("", 0)  # Player who the idol is played on and number of votes negated


if __name__ == "__main__":
    main()
