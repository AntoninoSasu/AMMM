'''
AMMM Lab Heuristics
BRKGA solver
Copyright 2020 Luis Velasco.

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <http://www.gnu.org/licenses/>.
'''

import math
import time
from Heuristics.solver import _Solver
from Heuristics.BRKGA_fwk.population import Population


class Solver_BRKGA(_Solver):

    def __init__(self, decoder, instance):
        self.decoder = decoder
        config = decoder.getConfiguration()
        self.population = Population(config)
        super().__init__(config, instance)

    def stopCriteria(self):
        self.elapsedEvalTime = time.time() - self.startTime
        return self.elapsedEvalTime > self.config.maxExecTime

    def solve(self, **kwargs):
        self.startTimeMeasure()

        incumbent = self.population.createDeterministicIndividual()
        initialSolution = kwargs.get('solution', None)
        if initialSolution is not None:
            incumbent['solution'] = initialSolution
            incumbent['fitness'] = initialSolution.getFitness()
            self.population.setIndividual(incumbent, 0)
        else:
            incumbent['solution'] = None
            incumbent['fitness'] = float('inf')
        self.writeLogLine(incumbent['fitness'], 0)
        self.initialFitness = incumbent['fitness']
        self.timeToBest = 0.0 if math.isfinite(incumbent['fitness']) else None

        generation = 0
        individualsDecoded = 0
        progress = kwargs.get('progress')
        bestDecodedFitness = float('inf')

        def record_decoded(individual):
            nonlocal bestDecodedFitness
            fitness = individual['fitness']
            if math.isfinite(fitness) and fitness < bestDecodedFitness - 1e-10:
                bestDecodedFitness = fitness
                if self.config.verbose:
                    elapsed = time.time() - self.startTime
                    print(f'  New best decoded chromosome: {fitness:.8f} '
                          f'(generation {generation + 1}, {elapsed:.2f} s)', flush=True)

        if self.config.verbose:
            print('BRKGA chromosome improvements (excluding the initial greedy solution):', flush=True)
        while True:
            bestIndividual, numDecoded, complete = self.decoder.decode(
                self.population.getGeneration(), should_stop=self.stopCriteria,
                on_decoded=record_decoded)
            individualsDecoded += numDecoded
            if incumbent['fitness'] > bestIndividual['fitness']:
                incumbent = bestIndividual
                self.timeToBest = time.time() - self.startTime
                self.writeLogLine(incumbent['fitness'], generation + 1)
            if complete:
                generation += 1
            if progress is not None:
                progress(generation if complete else generation + 1, incumbent['fitness'],
                         time.time() - self.startTime, complete)
            if not complete or self.stopCriteria(): break
            elites, nonElites = self.population.classifyIndividuals()
            mutants = self.population.generateMutantIndividuals()
            crossover = self.population.doCrossover(elites, nonElites)
            self.population.setGeneration(elites + crossover + mutants)

        self.writeLogLine(incumbent['fitness'], generation)
        self.generations = generation
        self.bestDecodedFitness = bestDecodedFitness
        if self.config.verbose:
            if math.isfinite(bestDecodedFitness):
                print(f'Best decoded chromosome: {bestDecodedFitness:.8f}', flush=True)
            else:
                print('No feasible chromosome was decoded.', flush=True)
        self.numSolutionsConstructed = individualsDecoded
        self.printPerformance()
        return incumbent['solution']


