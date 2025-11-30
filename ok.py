from riotwatcher import LolWatcher, ApiError
import pandas as pd
import numpy as np
import time

start_time = time.time()

# global variables
api_key = 'RGAPI-bf02c148-855d-428a-81b1-d4949848124b'
watcher = LolWatcher(api_key)
my_region = 'na1'

# read the xls file and obtain a dataset with leagueId's
data = pd.read_excel(r'C:\Users\elect\Desktop\UTSG\Ho ho ho\league_na1.xls')
df = pd.DataFrame(data, columns=['leagueId'])

# randomize the dataframe in order to randomly sample
df = df.reindex(np.random.permutation(df.index))

# the dictionary being exported into a new excel file
export_dict = {'Tier': [], 'Rank': [], 'Wins': [], 'Losses': [], 'Total Games Played': [], 'Summoner Level': [],
               'Total Mastery Points': [], 'Highest Mastery Points': [], 'Total Mastery Score': [],
               '# Champs Played': []}

# make a counter to break the for loop once we've made 1000 requests
counter = 0


for entry in df.itertuples():
    # gets a dictionary containing all players in the same league as the input leagueID.
    leagueID_dict = watcher.league.by_id(my_region, entry[1])

    # retrieve the tier of the current user (TODO: will be categorical, to be done in R)
    summ_tier = leagueID_dict['tier']
    export_dict['Tier'].append(summ_tier)

    # gets the rank of the current summoner (from 1-4) (TODO: will be categorical, to be done in R)
    summ_rank = leagueID_dict['entries'][0]['rank']
    export_dict['Rank'].append(summ_rank)

    # gets the total number of wins from the current summoner
    summ_wins = leagueID_dict['entries'][0]['wins']
    export_dict['Wins'].append(summ_wins)

    # gets the total number of losses from the current summoner
    summ_losses = leagueID_dict['entries'][0]['losses']
    export_dict['Losses'].append(summ_losses)

    # gets the total amount of ranked games played for the current user
    summ_total_games = leagueID_dict['entries'][0]['wins'] + leagueID_dict['entries'][0]['losses']
    export_dict['Total Games Played'].append(summ_total_games)

    # gets the summoner ID of the current user.
    # not to be exported.
    summ_id = watcher.summoner.by_id(my_region, leagueID_dict['entries'][0]['summonerId'])

    # returns a list of all champions this player has played that is at least champion mastery level 1
    # not to be exported.
    summ_champ = watcher.champion_mastery.by_summoner(my_region, leagueID_dict['entries'][0]['summonerId'])

    # returns the number of champions this player has played.
    total_champs = len(summ_champ)
    export_dict['# Champs Played'].append(total_champs)

    # sums up total champion mastery points of all champions this player has played
    total_champs_pts = 0
    for d in summ_champ:
        total_champs_pts += d['championPoints']
    export_dict['Total Mastery Points'].append(total_champs_pts)

    # the higher this value, the more likely this player is a one-trick (or plays a small subset of characters)
    highest_mastery = watcher.champion_mastery.by_summoner(my_region, leagueID_dict['entries'][0]['summonerId'])[0]['championPoints']
    export_dict['Highest Mastery Points'].append(highest_mastery)

    # gets the sum of a player's total champion mastery score
    summ_total_mast = watcher.champion_mastery.scores_by_summoner(my_region, leagueID_dict['entries'][0]['summonerId'])
    export_dict['Total Mastery Score'].append(summ_total_mast)

    # gets the summoner level of the current user
    summ_level = summ_id['summonerLevel']
    export_dict['Summoner Level'].append(summ_level)

    # counter stuff
    counter += 1
    if counter == 1000:
        break
    print(counter)

# check if key-value pairs are the same length (value-error)
print(len(export_dict['Tier']), len(export_dict['Rank']), len(export_dict['Wins']), len(export_dict['Losses']),
      len(export_dict['Total Games Played']), len(export_dict['Summoner Level']))

# the dataframe to be exported
lst = ['Tier', 'Rank', 'Wins', 'Losses', 'Total Games Played', 'Summoner Level', 'Total Mastery Points',
       'Highest Mastery Points', 'Total Mastery Score', '# Champs Played']
export_df = pd.DataFrame(export_dict, columns=lst)

export_df.to_excel(r'C:\Users\elect\Desktop\UTSG\Ho ho ho\export_dataframe.xls', index=False, header=True)

print("All done! Took", time.time() - start_time, " seconds to run")

