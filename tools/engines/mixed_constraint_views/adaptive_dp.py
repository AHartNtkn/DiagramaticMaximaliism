"""Balance joint-separator products on paths and use exact messages on other trees."""
from engine import Solver
from path_dp import PathSolver


class AdaptiveDP:
    def __init__(self, instance, commitments=None):
        self.instance = instance
        if all(len(neighbors) <= 2 for neighbors in instance.adjacency.values()):
            self.backend = PathSolver(instance, commitments)
            self.algorithm = 'balanced_joint_path_dp'
        else:
            self.backend = Solver(instance, commitments)
            self.algorithm = 'joint_tree_dp'

    def __getattr__(self, name):
        return getattr(self.backend, name)
