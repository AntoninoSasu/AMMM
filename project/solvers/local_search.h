#pragma once

#include "../problem.h"
#include <vector>

enum LS_strategy{Displacement};

std::vector<bool> localSearch(const Problem& problem, 
                              const std::vector<bool>& starting_solution,
                              LS_strategy strategy);

std::vector<bool> displacement(const Problem& problem, 
                               const std::vector<bool>& starting_solution);



