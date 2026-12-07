#include <algorithm>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <optional>
#include <queue>
#include <stdio.h>
#include <unordered_map>
#include <unordered_set>
#include <vector>

const std::unordered_set<char> validKeys = {'N', 'T', 'L', 'U'};
const char energyKey = 'E';
const char profitKey = 'P';

struct Problem {
  std::unordered_map<char, int> parameters;
  std::vector<int> energy;
  std::vector<int> profit;

  void print() {
    std::cout << '{';
    for (auto [key, val] : parameters) {
      std::cout << key << ':' << val << ',';
    }
    std::cout << '}' << '\n' << "energy: [";
    for (auto val : energy) {
      std::cout << val << ' ';
    }
    std::cout << ']' << '\n' << "profit: [";
    for (auto val : profit) {
      std::cout << val << ' ';
    }
    std::cout << ']' << '\n';
  };
};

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

  if (stream.bad())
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

struct timeQuant {
  int problemPosition;
  double factor;
};

// factor obtention can be improved but would require dynamic programming to
// vary what section we pick
double obtainFactor(const Problem &problem, int i) {
  int L = problem.parameters.at('L');
  // we are using L so if L = 4, initial is 2 and final is 1 (counted as array
  // end), therefore 4 total
  int initialI = std::max(i - (L - 1) / 2, 0);
  int finalI = std::min(i + L / 2, (int)problem.energy.size() - 1);
  int extraToAdd = std::max(initialI - (i - L / 2) + (i + L / 2) - finalI, 1);

  double totalEnergy{}, totalProfit{};
  //    for (; extraToAdd > 0; extraToAdd--) {
  //        totalEnergy += problem.energy[i];
  //        totalProfit += problem.profit[i];
  //    }

  for (int x = initialI; x <= finalI; x++) {
    double multiplier =
        (double)(L / 2 - std::abs(x - i)) / std::min((L / 2), 1);
    totalEnergy += multiplier * problem.energy[x];
    totalProfit += multiplier * problem.profit[x];
  }

  return totalEnergy > 0 ? extraToAdd * totalProfit / totalEnergy : INT_MAX;
}

std::vector<bool> greedySolve(Problem problem) {
  auto comparator = [](const timeQuant &a, const timeQuant &b) {
    return a.factor < b.factor ||
           (a.factor == b.factor && a.problemPosition < b.problemPosition);
  };
  std::priority_queue<timeQuant, std::vector<timeQuant>, decltype(comparator)>
      efficientPoints;
  std::vector<double> initialPositionFactors(problem.energy.size());

  for (size_t i = 0; i < problem.energy.size(); i++) {
    double factor = obtainFactor(problem, i);
    efficientPoints.push({.problemPosition = (int)i, .factor = factor});
    initialPositionFactors[i] = factor;
  }

  // we choose the most efficient spot and advance from there each time to left
  // or right if we meet conditions and it is more efficient
  std::vector<bool> result(problem.energy.size(), false);
  int groupSize{}, accProfit{};
  while (accProfit < problem.parameters.at('T') && !efficientPoints.empty()) {
    // we pick the best point we have
    const auto best = efficientPoints.top();
    efficientPoints.pop();
    if (result[best.problemPosition] ||
        (best.problemPosition > 0 && result[best.problemPosition - 1]) ||
        (best.problemPosition < (int)result.size() - 1 &&
         result[best.problemPosition + 1])) {
      continue; // skip if we have already marked it
    }
    // we fill the min L, max U

    std::cout << best.problemPosition << ' ' << best.factor << '\n';
    groupSize = 1;
    result[best.problemPosition] = true;
    accProfit += problem.profit[best.problemPosition];
    int left = best.problemPosition - 1, right = best.problemPosition + 1;
    while (groupSize < problem.parameters.at('U') && left >= 0 &&
           right < problem.energy.size()) {
      if (initialPositionFactors[left] >= initialPositionFactors[right] &&
          ((left >= 1 && !result[left - 1]) || left == 0)) {
        result[left] = true;
        accProfit += problem.profit[left];
        left--;
      } else if ((right < problem.energy.size() - 1 && !result[right + 1]) ||
                 right == problem.energy.size() - 1) {
        result[right] = true;
        accProfit += problem.profit[right];
        right++;
      } else
        return {};
      groupSize++;
    }

    while (groupSize < problem.parameters.at('L') &&
           ((left >= 1 && !result[left - 1]) || left == 0)) {
      accProfit += problem.profit[left];
      result[left] = true;
      left--;
      groupSize++;
    }
    while (groupSize < problem.parameters.at('L') &&
           ((right < problem.energy.size() - 1 && !result[right + 1]) ||
            right == problem.energy.size() - 1)) {
      accProfit += problem.profit[right];
      result[right] = true;
      right++;
      groupSize++;
    }
  }

  return accProfit >= problem.parameters.at('T') ? result : std::vector<bool>{};
}

int main(int argc, char **argv) {
  if (argc != 2)
    exit(1);

  std::filesystem::path path(argv[1]);
  Problem problem = loadConfig(path).value();

  problem.print();

  auto solution = greedySolve(problem);
  if (solution.empty()) {
    std::cout << "Couldn't find solution w/ greedy";
    exit(1);
  }

  int start = -1;
  for (auto x : solution) {
    std::cout << x << ' ';
  }
  std::cout << '\n';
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
