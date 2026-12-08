#include "problem.h"
#include "solvers/grasp.h"
#include "solvers/greedy.h"
#include "solvers/local_search.h"

#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <optional>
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
  if (argc != 3 && argc != 5) {
    std::cerr << "Usage: " << argv[0]
              << " [greedy|local-search|grasp] instance.dat [iterations alpha]\n";
    return 1;
  }

  std::filesystem::path path(argv[2]);
  Problem problem = loadConfig(path).value();

  const std::string algorithm = argv[1];
  if (argc == 5 && algorithm != "grasp") {
    std::cerr << "Iterations, alpha are only available for GRASP.\n";
    return 1;
  }
  std::vector<bool> solution;
  if (algorithm == "greedy" || algorithm == "local-search") {
    solution = greedySolve(problem, greedy::bestAndPop);
    if (solution.empty()) {
      std::cout << "Couldn't find solution w/ greedy";
      exit(1);
    }
    if (algorithm == "local-search")
      solution = localSearch(problem, solution, LS_strategy::Displacement);
  } else if (algorithm == "grasp") {
    if (argc == 3) {
      solution = graspSolve(problem, 1000, 0.4);
    } else {
      int iterations = std::stoi(argv[3]);
      double alpha = std::stod(argv[4]);
      solution = graspSolve(problem, iterations, alpha);
    }
  } else {
    std::cerr << "Unknown algorithm: " << algorithm << '\n';
    return 1;
  }

  // problem.print();

  if (solution.empty()) {
    std::cerr << "Couldn't find a solution with " << algorithm << '\n';
    exit(1);
  }

  int start = -1;
  int sum = 0;
  for (int i = 0; i < solution.size(); i++) {
      if (solution[i])
          sum += problem.energy[i];
  }

  std::cout << sum << '\n';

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
