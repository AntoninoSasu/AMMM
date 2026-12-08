#include "grasp.h"
#include "local_search.h"

#include <algorithm>
#include <optional>
#include <random>
#include <stdexcept>
#include <vector>

std::optional<timeQuant> computeRCL(candidateQueue &queue,
                                    const std::vector<bool> &partialSolution,
                                    int maxRun, double alpha,
                                    std::mt19937 &rng) {
  if (!(alpha >= 0.0 && alpha <= 1.0))
    throw std::invalid_argument("alpha must be between 0 and 1");

  candidateQueue remaining = queue;
  std::vector<timeQuant> valid;
  while (!remaining.empty()) {
    const timeQuant candidate = remaining.top();
    remaining.pop();
    const int pos = candidate.problemPosition;
    if (pos >= 0 && pos < partialSolution.size() && !partialSolution[pos] &&
        resultingGroupSize(partialSolution, pos) <= maxRun)
      valid.push_back(candidate);
  }

  if (valid.empty())
    return std::nullopt;

  // scores are ordered from highest to lowest by the priority queue
  const double best = valid.front().factor;
  const double worst = valid.back().factor;
  const double cutoff = best - alpha * (best - worst);

  // we delete everything with factor < cutoff
  valid.erase(std::find_if(valid.begin(), valid.end(),
                           [&](const timeQuant &candidate) {
                             return candidate.factor < cutoff;
                           }),
              valid.end());
  std::uniform_int_distribution<std::size_t> pick(0, valid.size() - 1);
  const timeQuant chosen = valid[pick(rng)];

  // remove chosen from greedy's queue
  candidateQueue kept;
  bool removed = false;
  while (!queue.empty()) {
    const auto candidate = queue.top();
    queue.pop();
    if (!removed && candidate.problemPosition == chosen.problemPosition)
      removed = true;
    else
      kept.push(candidate);
  }
  queue = std::move(kept);
  return chosen;
}

std::vector<bool> graspSolve(const Problem &problem, int iterations,
                             double alpha) {
  if (iterations <= 0 || !(alpha >= 0.0 && alpha <= 1.0))
    throw std::invalid_argument(
        "iterations must be positive and alpha between 0 and 1");

  std::mt19937 rng(std::random_device{}());
  std::vector<bool> bestSolution;
  int bestEnergy = 0;
  for (int i = 0; i < iterations; i++) {
    candidateSelector selector = [&](candidateQueue &queue,
                                     const std::vector<bool> &partialSolution) {
      return computeRCL(queue, partialSolution, problem.parameters.at('U'),
                        alpha, rng);
    };

    auto solution = greedySolve(problem, selector);
    if (solution.empty())
      continue;
    solution = localSearch(problem, solution, LS_strategy::Displacement);
    int energy = 0;
    for (int j = 0; j < solution.size(); j++)
      if (solution[j])
        energy += problem.energy[j];
    if (bestSolution.empty() || energy < bestEnergy) {
      bestEnergy = energy;
      bestSolution = std::move(solution);
    }
  }
  return bestSolution;
}
