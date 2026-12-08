#pragma once

#include "../problem.h"
#include <functional>
#include <optional>
#include <queue>
#include <vector>

struct timeQuant {
  int problemPosition;
  double factor;
};

struct comparator {
    bool operator()(const timeQuant& a, const timeQuant& b) const {
        return a.factor < b.factor ||
               (a.factor == b.factor && a.problemPosition < b.problemPosition);
    }
};

using candidateQueue = std::priority_queue<timeQuant, std::vector<timeQuant>, comparator>;

int resultingGroupSize(const std::vector<bool>& result, int pos);

using candidateSelector = std::function<std::optional<timeQuant>(candidateQueue&, const std::vector<bool>&)>;
std::vector<bool> greedySolve(Problem problem, const candidateSelector& findAndPop);

namespace greedy {
    constexpr auto bestAndPop = [](candidateQueue& queue, const std::vector<bool>&) {
        auto best = queue.top();
        queue.pop();
        return best;
    };
};
