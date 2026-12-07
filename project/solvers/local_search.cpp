#include "local_search.h"

#include <algorithm>
#include <climits>
#include <cstdlib>
#include <filesystem>
#include <iostream>
#include <queue>

std::vector<bool> localSearch(const Problem& problem,
                              const std::vector<bool>& starting_solution,
                              LS_strategy strategy)
{   
    switch (strategy){
        case Displacement:
            return displacement(problem, starting_solution);
            break;
        default:
            std::cout << "Not valid strategy\n";
            return {};
    } 
}

std::vector<bool> displacement(const Problem& problem, 
                               const std::vector<bool>& starting_solution)
{
    std::vector<std::pair<int, int>> blocks;
    int profit{};
    int energy{};
    const int N = starting_solution.size();
    const int T = problem.parameters.at('T');
    const int U = problem.parameters.at('U');
    const auto& P = problem.profit;
    const auto& E = problem.energy;

    std::vector<bool> final_solution{starting_solution};
    
    // Read data and ,blocks starting and ending points    
    for (int i = 0; i < N; i++) {
        if (!final_solution[i]) continue;
        int s = i;
        while (i < N && final_solution[i]) { profit += P[i]; energy += E[i]; i++; }
        blocks.push_back({s, i - 1});
    }

    // For every block, try moving one step 
    // If better than starting choose that one
    bool locally_optimal = false;
    while(!locally_optimal){
        locally_optimal = true;
        int newProfit{};
        int newEnergy{};
        for(int i = 0; i < blocks.size(); i++){
            
            // Move block right
            if (blocks[i].second + 1 < N){
                newProfit = profit - P[blocks[i].first];
                newProfit += P[blocks[i].second + 1];
                newEnergy = energy - E[blocks[i].first];
                newEnergy += E[blocks[i].second + 1];
                
                bool isBetter = newProfit >= T && newEnergy < energy;
                bool collision = (i!= blocks.size() - 1) && blocks[i].second + 2 == blocks[i+1].first;

                if (isBetter && (!collision ||
                   (blocks[i].second - blocks[i].first + blocks[i+1].second - blocks[i+1].first + 2 <=U)))
                { 
                    // Found Solution
                    profit = newProfit;
                    energy = newEnergy;
                    final_solution[blocks[i].first] = false;
                    final_solution[blocks[i].second + 1] = true;
                    blocks[i].first++; blocks[i].second++; 
                    if (collision){
                        blocks[i].second = blocks[i+1].second;
                        blocks.erase(blocks.begin() + i + 1);
                    }
                    locally_optimal = false;
                    break;
                }
            }

            // Move block left
            if (blocks[i].first - 1 >= 0){
                newProfit = profit - P[blocks[i].second];
                newProfit += P[blocks[i].first - 1];
                newEnergy = energy - E[blocks[i].second];
                newEnergy += E[blocks[i].first - 1];

                bool isBetter = newProfit >= T && newEnergy < energy;
                bool collision = (i != 0) && blocks[i].first - 2 == blocks[i-1].second;  

                if (isBetter && (!collision ||
                    (blocks[i].second - blocks[i].first + blocks[i-1].second - blocks[i-1].first + 2 <=U)))
                { 
                    // Found Solution
                    profit = newProfit;
                    energy = newEnergy;
                    final_solution[blocks[i].second] = false;
                    final_solution[blocks[i].first - 1] = true;
                    blocks[i].first--; blocks[i].second--;
                    if (collision){
                        blocks[i-1].second = blocks[i].second;
                        blocks.erase(blocks.begin() + i);
                    }
                    locally_optimal = false;
                    break;
                }
            } 

        }

    }
            
    return final_solution;

}



