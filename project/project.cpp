#include "solvers/greedy.h"
#include "problem.h"

#include <algorithm>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <optional>
#include <queue>
#include <stdio.h>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

const std::unordered_set<char> validKeys = {'N', 'T', 'L', 'U'};
const char energyKey = 'E';
const char profitKey = 'P';

std::vector<int> readVector(std::ifstream &stream) {
  std::vector<int> v;
  char aux;
  int value;

  if (!(stream >> aux) || aux != '[') {
    stream.setstate(std::ios::failbit);
    return v;
  }

  while (stream >> std::ws && stream.peek() != ']') {
    if (!(stream >> value))
      return v;
    v.push_back(value);
  }

  if (!(stream >> aux) || aux != ']')
    stream.setstate(std::ios::failbit);

  return v;
}

std::optional<Problem> loadConfig(std::filesystem::path &path) {
  Problem problem{};
  std::ifstream stream(path);

  if (!stream)
    return std::nullopt;
  char key, aux;
  while (stream >> key) {
    if (!(stream >> aux) || aux != '=')
      return std::nullopt;

    if (validKeys.count(key) > 0) {
      int value;

      if (!(stream >> value))
        return std::nullopt;
      problem.parameters[key] = value;
    } else if (key == energyKey) {
      problem.energy = readVector(stream);
    } else if (key == profitKey) {
      problem.profit = readVector(stream);
    } else
      return std::nullopt;

    if (!(stream >> aux) || aux != ';')
      return std::nullopt;
  }

  return problem;
}

int main(int argc, char **argv) {
  if (argc != 2 && argc != 3) {
    std::cerr << "Usage: " << argv[0]
              << " [greedy|local-search|grasp] instance.dat\n";
    return 1;
  }

  const std::string algorithm = argc == 3 ? argv[1] : "greedy";
  if (algorithm == "local-search" || algorithm == "grasp") {
    std::cerr << "Algorithm '" << algorithm << "' is not implemented yet.\n";
    return 1;
  }
  if (algorithm != "greedy") {
    std::cerr << "Unknown algorithm: " << algorithm << '\n';
    return 1;
  }

  std::filesystem::path path(argv[argc - 1]);
  auto loaded = loadConfig(path);
  if (!loaded) {
    std::cerr << "Could not load instance: " << path << '\n';
    return 1;
  }
  Problem problem = std::move(*loaded);

  problem.print();

  auto solution = greedySolve(problem);
  if (solution.empty()) {
    std::cout << "Couldn't find solution w/ greedy";
    exit(1);
  }

  int start = -1;
  for (size_t i = 0; i < solution.size(); i++) {
    if (start == -1 && solution[i])
      start = i;
    else if (start != -1 && !solution[i]) {
      std::cout << start + 1 << ' ' << i << '\n';
      start = -1;
    }
  }

  if (start != -1)
    std::cout << start + 1 << ' ' << solution.size();

  return 0;
}
