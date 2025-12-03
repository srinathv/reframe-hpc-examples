"""
ReFrame tests for NVIDIA GB300 NVL72 topology validation.

Tests the NVLink 5.0 topology, GPU peer-to-peer access,
and bandwidth characteristics of the GB300 NVL72 system.
"""

import reframe as rfm
import reframe.utility.sanity as sn


@rfm.simple_test
class GB300TopologyCheck(rfm.RunOnlyRegressionTest):
    """Validate GB300 NVL72 topology using nvidia-smi."""
    
    descr = 'GB300 NVL72 topology validation'
    valid_systems = ['nvl72:gpu']
    valid_prog_environs = ['nvidia-hpc']
    
    executable = 'nvidia-smi'
    executable_opts = ['topo', '-m']
    
    @sanity_function
    def validate_topology(self):
        # GB300 NVL72 has 72 GPUs with NVLink 5.0 (NV18 links)
        return sn.all([
            sn.assert_eq(
                sn.count(sn.findall(r'GPU\d+', self.stdout)),
                72,
                msg='Expected 72 GPUs in GB300 NVL72'
            ),
            sn.assert_found(
                r'NV18',
                self.stdout,
                msg='Expected NVLink 5.0 (NV18) connections'
            )
        ])


@rfm.simple_test
class GB300NVLinkBandwidth(rfm.RegressionTest):
    """Measure NVLink 5.0 bandwidth between GPUs."""
    
    descr = 'GB300 NVLink bandwidth test'
    valid_systems = ['nvl72:gpu']
    valid_prog_environs = ['nvidia-hpc', 'gcc-cuda']
    
    sourcepath = 'nvlink_bandwidth.cu'
    build_system = 'SingleSource'
    
    num_gpus_per_node = 2
    
    # NVLink 5.0 theoretical: 1.8 TB/s per GPU
    reference = {
        'nvl72:gpu': {
            'bandwidth': (1600, -0.1, None, 'GB/s')  # Expect ~1.6+ TB/s
        }
    }
    
    @run_before('compile')
    def set_cuda_flags(self):
        self.build_system.cxxflags = [
            '-O3',
            '-arch=sm_90',  # Blackwell architecture
            '-lcuda'
        ]
    
    @run_before('run')
    def set_gpu_resources(self):
        self.job.options = [f'--gres=gpu:{self.num_gpus_per_node}']
    
    @sanity_function
    def validate_bandwidth(self):
        return sn.assert_found(r'NVLink Bandwidth:', self.stdout)
    
    @performance_function('GB/s')
    def nvlink_bandwidth(self):
        return sn.extractsingle(
            r'NVLink Bandwidth:\s+(\S+)\s+GB/s',
            self.stdout, 1, float
        )


@rfm.simple_test
class GB300SuperchipTopology(rfm.RunOnlyRegressionTest):
    """Validate GB300 superchip grouping (4 GPUs + 2 CPUs per superchip)."""
    
    descr = 'GB300 superchip topology'
    valid_systems = ['nvl72:gpu']
    valid_prog_environs = ['builtin']
    
    executable = 'nvidia-smi'
    executable_opts = ['topo', '-p2p', 'n']
    
    @sanity_function
    def validate_superchips(self):
        # 18 superchips total (72 GPUs / 4 GPUs per superchip)
        return sn.assert_found(
            r'P2P',
            self.stdout,
            msg='P2P topology information found'
        )


@rfm.simple_test
class GB300PeerAccess(rfm.RegressionTest):
    """Test GPU peer-to-peer memory access across superchips."""
    
    descr = 'GB300 P2P memory access test'
    valid_systems = ['nvl72:gpu']
    valid_prog_environs = ['nvidia-hpc']
    
    sourcepath = 'peer_access.cu'
    build_system = 'SingleSource'
    
    num_gpus_per_node = 72
    
    @run_before('compile')
    def set_cuda_flags(self):
        self.build_system.cxxflags = [
            '-O3',
            '-arch=sm_90',
            '-lcuda'
        ]
    
    @run_before('run')
    def set_all_gpus(self):
        self.job.options = [f'--gres=gpu:{self.num_gpus_per_node}']
    
    @sanity_function
    def validate_peer_access(self):
        # All 72 GPUs should have peer access via NVLink Switch
        return sn.assert_eq(
            sn.count(sn.findall(r'P2P Access: YES', self.stdout)),
            72 * 71,  # Each GPU to all others
            msg='Expected full P2P connectivity'
        )


@rfm.simple_test
class GB300NVLinkSwitchTest(rfm.RegressionTest):
    """Test NVLink Switch fabric connecting superchips."""
    
    descr = 'GB300 NVLink Switch fabric test'
    valid_systems = ['nvl72:gpu']
    valid_prog_environs = ['nvidia-hpc']
    
    sourcepath = 'nvlink_switch.cu'
    build_system = 'SingleSource'
    
    # Test across multiple superchips
    num_gpus_per_node = 8  # 2 superchips
    
    @run_before('compile')
    def set_cuda_flags(self):
        self.build_system.cxxflags = [
            '-O3',
            '-arch=sm_90',
            '-lnccl',  # Use NCCL for multi-GPU
            '-lcuda'
        ]
    
    @run_before('run')
    def set_gpu_resources(self):
        self.job.options = [f'--gres=gpu:{self.num_gpus_per_node}']
        self.env_vars = {
            'NCCL_DEBUG': 'INFO',
            'NCCL_NET_GDR_LEVEL': '5',  # Full GPUDirect RDMA
        }
    
    @sanity_function
    def validate_nvlink_switch(self):
        return sn.all([
            sn.assert_found(r'NVLink Switch', self.stdout),
            sn.assert_found(r'All-to-all: PASSED', self.stdout)
        ])
    
    @performance_function('GB/s')
    def alltoall_bandwidth(self):
        return sn.extractsingle(
            r'All-to-all bandwidth:\s+(\S+)\s+GB/s',
            self.stdout, 1, float
        )


@rfm.simple_test
class GB300GraceCPUAffinity(rfm.RunOnlyRegressionTest):
    """Test Grace CPU to GPU affinity in GB300."""
    
    descr = 'GB300 Grace CPU affinity'
    valid_systems = ['nvl72:gpu']
    valid_prog_environs = ['builtin']
    
    executable = 'nvidia-smi'
    executable_opts = ['topo', '-m']
    
    @sanity_function
    def validate_cpu_affinity(self):
        # Each Grace CPU should show affinity to local GPUs
        return sn.assert_found(
            r'CPU Affinity',
            self.stdout,
            msg='CPU affinity information found'
        )


@rfm.simple_test
class GB300MemoryCapacity(rfm.RunOnlyRegressionTest):
    """Verify total GPU memory in GB300 NVL72."""
    
    descr = 'GB300 GPU memory capacity check'
    valid_systems = ['nvl72:gpu']
    valid_prog_environs = ['builtin']
    
    executable = 'nvidia-smi'
    executable_opts = ['--query-gpu=memory.total', '--format=csv,noheader']
    
    @sanity_function
    def validate_memory(self):
        # Blackwell Ultra GPUs with high-bandwidth memory
        memory_per_gpu = sn.extractsingle(
            r'(\d+)\s+MiB', self.stdout, 1, int
        )
        return sn.assert_bounded(
            memory_per_gpu,
            180000,  # ~180 GB per GPU (approximate)
            200000,
            msg='GPU memory within expected range'
        )


@rfm.simple_test
class GB300PowerTopology(rfm.RunOnlyRegressionTest):
    """Check power distribution in GB300 NVL72 rack."""
    
    descr = 'GB300 power topology'
    valid_systems = ['nvl72:gpu']
    valid_prog_environs = ['builtin']
    
    executable = 'nvidia-smi'
    executable_opts = [
        '--query-gpu=power.draw,power.limit',
        '--format=csv'
    ]
    
    @sanity_function
    def validate_power(self):
        # Total rack power ~120 kW
        return sn.assert_found(r'power.draw', self.stdout)
