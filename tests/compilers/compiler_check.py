"""
ReFrame tests for HPC compiler availability and basic functionality.

Tests GCC, Cray, NVIDIA HPC SDK, Intel oneAPI, and AOCC compilers.
"""

import reframe as rfm
import reframe.utility.sanity as sn


@rfm.simple_test
class CompilerVersionCheck(rfm.RunOnlyRegressionTest):
    """Check compiler version for all environments."""
    
    descr = 'Compiler version check'
    valid_systems = ['*']
    valid_prog_environs = ['gcc', 'cray', 'nvidia-hpc', 'intel', 'aocc']
    
    @run_before('run')
    def set_compiler_command(self):
        if self.current_environ.name == 'gcc':
            self.executable = 'gcc'
        elif self.current_environ.name == 'cray':
            self.executable = 'cc'
        elif self.current_environ.name == 'nvidia-hpc':
            self.executable = 'nvc'
        elif self.current_environ.name == 'intel':
            self.executable = 'icx'
        elif self.current_environ.name == 'aocc':
            self.executable = 'clang'
        
        self.executable_opts = ['--version']
    
    @sanity_function
    def validate_version(self):
        return sn.assert_found(r'[Vv]ersion|[Rr]elease', self.stdout)


@rfm.simple_test
class CompilerOptimizationTest(rfm.RegressionTest):
    """Test different optimization levels."""
    
    descr = 'Compiler optimization test'
    valid_systems = ['*']
    valid_prog_environs = ['gcc', 'nvidia-hpc', 'intel']
    
    sourcepath = 'matrix_mul.c'
    build_system = 'SingleSource'
    
    opt_level = parameter(['-O0', '-O1', '-O2', '-O3', '-Ofast'])
    
    @run_before('compile')
    def set_optimization(self):
        self.build_system.cflags = [self.opt_level]
    
    @sanity_function
    def validate_result(self):
        return sn.assert_found(r'PASSED', self.stdout)
    
    @performance_function('ms')
    def execution_time(self):
        return sn.extractsingle(
            r'Time:\s+(\S+)\s+ms', self.stdout, 1, float
        )
