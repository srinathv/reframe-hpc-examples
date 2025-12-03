"""
ReFrame tests for different MPI implementations.

Tests OpenMPI, MPICH, Intel MPI, and Cray MPICH implementations
to ensure proper installation and basic functionality.
"""

import reframe as rfm
import reframe.utility.sanity as sn


@rfm.simple_test
class MPIHelloWorld(rfm.RegressionTest):
    """Basic MPI Hello World test for all MPI implementations."""
    
    descr = 'MPI Hello World test'
    valid_systems = ['*']
    valid_prog_environs = ['openmpi', 'mpich', 'intel-mpi', 'cray-mpich']
    
    sourcepath = 'mpi_hello.c'
    build_system = 'SingleSource'
    
    num_tasks = 4
    num_tasks_per_node = 4
    
    @run_before('compile')
    def set_compiler_flags(self):
        self.build_system.cflags = ['-O2']
    
    @sanity_function
    def validate_hello(self):
        return sn.assert_eq(
            sn.count(sn.findall(r'Hello from rank', self.stdout)),
            self.num_tasks
        )


@rfm.simple_test
class MPIPingPong(rfm.RegressionTest):
    """MPI point-to-point latency test."""
    
    descr = 'MPI ping-pong latency'
    valid_systems = ['*']
    valid_prog_environs = ['openmpi', 'mpich', 'intel-mpi']
    
    sourcepath = 'mpi_pingpong.c'
    build_system = 'SingleSource'
    
    num_tasks = 2
    num_tasks_per_node = 2
    
    @sanity_function
    def validate_pingpong(self):
        return sn.assert_found(r'Latency:', self.stdout)
    
    @performance_function('us', perf_key='latency')
    def extract_latency(self):
        return sn.extractsingle(
            r'Latency:\s+(\S+)\s+us', self.stdout, 1, float
        )


@rfm.simple_test
class MPIBandwidth(rfm.RegressionTest):
    """MPI bandwidth test for different message sizes."""
    
    descr = 'MPI bandwidth measurement'
    valid_systems = ['*']
    valid_prog_environs = ['openmpi', 'mpich']
    
    sourcepath = 'mpi_bandwidth.c'
    build_system = 'SingleSource'
    
    num_tasks = 2
    num_tasks_per_node = 2
    
    # Parameter sweep for message sizes
    msg_size = parameter([1024, 4096, 16384, 65536, 1048576])
    
    @run_before('run')
    def set_exec_opts(self):
        self.executable_opts = [str(self.msg_size)]
    
    @sanity_function
    def validate_bandwidth(self):
        return sn.assert_found(r'Bandwidth:', self.stdout)
    
    @performance_function('MB/s', perf_key='bandwidth')
    def extract_bandwidth(self):
        return sn.extractsingle(
            r'Bandwidth:\s+(\S+)\s+MB/s', self.stdout, 1, float
        )


@rfm.simple_test
class MPICollectiveTest(rfm.RegressionTest):
    """Test MPI collective operations."""
    
    descr = 'MPI collective operations test'
    valid_systems = ['*']
    valid_prog_environs = ['openmpi', 'mpich', 'intel-mpi']
    
    sourcepath = 'mpi_collectives.c'
    build_system = 'SingleSource'
    
    num_tasks = 8
    num_tasks_per_node = 8
    
    @sanity_function
    def validate_collectives(self):
        patterns = [
            r'MPI_Bcast.*PASSED',
            r'MPI_Reduce.*PASSED',
            r'MPI_Allreduce.*PASSED',
            r'MPI_Gather.*PASSED',
            r'MPI_Scatter.*PASSED',
        ]
        return sn.all([
            sn.assert_found(pattern, self.stdout) for pattern in patterns
        ])


@rfm.simple_test
class MPIVersionCheck(rfm.RunOnlyRegressionTest):
    """Check MPI implementation version and features."""
    
    descr = 'MPI version and feature check'
    valid_systems = ['*']
    valid_prog_environs = ['openmpi', 'mpich', 'intel-mpi', 'cray-mpich']
    
    @run_before('run')
    def set_executable(self):
        if self.current_environ.name == 'openmpi':
            self.executable = 'ompi_info'
        elif self.current_environ.name == 'mpich':
            self.executable = 'mpiexec'
            self.executable_opts = ['--version']
        elif self.current_environ.name == 'intel-mpi':
            self.executable = 'mpirun'
            self.executable_opts = ['--version']
        elif self.current_environ.name == 'cray-mpich':
            self.executable = 'cc'
            self.executable_opts = ['--version']
    
    @sanity_function
    def validate_version(self):
        return sn.assert_found(r'[Vv]ersion', self.stdout)


@rfm.simple_test
class MPIThreadSupport(rfm.RegressionTest):
    """Test MPI thread support levels."""
    
    descr = 'MPI thread support test'
    valid_systems = ['*']
    valid_prog_environs = ['openmpi', 'mpich', 'intel-mpi']
    
    sourcepath = 'mpi_threads.c'
    build_system = 'SingleSource'
    
    num_tasks = 2
    num_tasks_per_node = 2
    
    # Test different thread levels
    thread_level = parameter([
        'MPI_THREAD_SINGLE',
        'MPI_THREAD_FUNNELED',
        'MPI_THREAD_SERIALIZED',
        'MPI_THREAD_MULTIPLE'
    ])
    
    @run_before('compile')
    def set_defines(self):
        self.build_system.cflags = [
            f'-DTHREAD_LEVEL={self.thread_level}',
            '-pthread'
        ]
    
    @sanity_function
    def validate_thread_support(self):
        return sn.assert_found(r'Thread support:', self.stdout)
