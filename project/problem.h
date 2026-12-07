#pragma once

#include <iostream>
#include <unordered_map>
#include <vector>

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

