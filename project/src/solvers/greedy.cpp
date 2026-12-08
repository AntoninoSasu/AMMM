#include "greedy.h"

#include <algorithm>
#include <cstdlib>
#include <functional>
#include <optional>
#include <queue>
#include <utility>
#include <vector>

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

  for (int x = initialI; x <= finalI; x++) {
    double multiplier =
        (double)std::abs(L / 2 - std::abs(x - i)) / std::max((L / 2), 1);
    totalEnergy += multiplier * problem.energy[x];
    totalProfit += multiplier * problem.profit[x];
  }

  return extraToAdd * (totalProfit + 1) / (totalEnergy + 1);
}

int resultingGroupSize(const std::vector<bool> &result, int pos) {
  int n = result.size();
  int size = 1;

  for (int i = pos - 1; i >= 0 && result[i]; i--)
    size++;
  for (int i = pos + 1; i < n && result[i]; i++)
    size++;

  return size;
}

int findFirstEmpty(const std::vector<bool> &result, int pos, bool goingRight) {
  for (int i = pos; i >= 0 && i < result.size(); goingRight ? i++ : i--) {
    if (!result[i])
      return i;
  }
  return goingRight ? result.size() : -1;
}

using candidateQueue =
    std::priority_queue<timeQuant, std::vector<timeQuant>, comparator>;

std::vector<bool>
greedySolve(Problem problem, const candidateSelector& findAndPop) {
  const int minRun = problem.parameters.at('L');
  const int maxRun = problem.parameters.at('U');
  const int N = problem.energy.size();

  candidateQueue efficientPoints;
  std::vector<double> initialPositionFactors(N);

  for (size_t i = 0; i < N; i++) {
    double factor = obtainFactor(problem, i);
    efficientPoints.push({.problemPosition = (int)i, .factor = factor});
    initialPositionFactors[i] = factor;
  }

  // we choose the most efficient spot and advance from there each time to left
  // or right if we meet conditions and it is more efficient
  std::vector<bool> result(N, false);
  int accProfit{};
  while (accProfit < problem.parameters.at('T') && !efficientPoints.empty()) {
    // we pick the best point we have
    const std::optional<timeQuant> selected = findAndPop(efficientPoints, result);
    if (!selected) break;
    const timeQuant best = *selected;

    const int pos = best.problemPosition;
    if (result[pos])
      continue;

    std::vector<bool> tentativeResult = result;
    int tentativeProfit = accProfit;
    int groupSize = resultingGroupSize(tentativeResult, pos);
    if (groupSize > maxRun)
      continue;

    tentativeResult[pos] = true;
    tentativeProfit += problem.profit[pos];

    while (groupSize < maxRun) {
      int left = findFirstEmpty(tentativeResult, pos - 1, false);
      int right = findFirstEmpty(tentativeResult, pos + 1, true);
      const bool canLeft = left >= 0 && resultingGroupSize(tentativeResult, left) <= maxRun;
      const bool canRight = right < N && resultingGroupSize(tentativeResult, right) <= maxRun;
      if (!canLeft && !canRight)
        break;

      const int next = canLeft && (!canRight ||
          initialPositionFactors[left] >=initialPositionFactors[right]) ? left : right;

      groupSize = resultingGroupSize(tentativeResult, next);
      tentativeResult[next] = true;
      tentativeProfit += problem.profit[next];
    }

    if (groupSize >= minRun && groupSize <= maxRun) {
      result = std::move(tentativeResult); //we avoid copying a 2nd time
      accProfit = tentativeProfit;
    }
  }

  return accProfit >= problem.parameters.at('T') ? result : std::vector<bool>{};
}
