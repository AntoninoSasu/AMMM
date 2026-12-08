#pragma once

#include "../problem.h"
#include "greedy.h"
#include <random>
#include <vector>

std::optional<timeQuant> computeRCL(candidateQueue &queue,
                                    const std::vector<bool> &partialSolution,
                                    int maxRun, double alpha,
                                    std::mt19937 &rng);
std::vector<bool> graspSolve(const Problem &problem, int iterations,
                             double alpha);
