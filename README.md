# ReFrame HPC Testing Examples

A comprehensive collection of [ReFrame](https://reframe-hpc.readthedocs.io/) regression tests and benchmarks for HPC systems, covering different MPI implementations, compilers, and GPU architectures.

## Overview

[ReFrame](https://github.com/reframe-hpc/reframe) is a powerful Python framework for writing portable regression tests and benchmarks for HPC systems. This repository demonstrates best practices and patterns for testing:

- Multiple MPI implementations (OpenMPI, MPICH, Intel MPI, Cray MPI)
- Various HPC compilers (GCC, Cray, NVIDIA HPC SDK, Intel)
- GPU architectures (NVIDIA CUDA, AMD ROCm)
- Advanced interconnects (NVLink, NVLink Switch, InfiniBand)
- Modern HPC platforms (NVIDIA GB300 NVL72, AMD MI300X)

## Repository Structure

```
reframe-hpc-examples/
├── config/
│   ├── settings.py              # ReFrame configuration
│   ├── systems.py               # System definitions
│   └── environments.py          # Programming environments
├── tests/
│   ├── mpi/
│   │   ├── osu_benchmarks.py    # OSU MPI micro-benchmarks
│   │   ├── mpi_flavors.py       # Test different MPI implementations
│   │   └── mpi_collectives.py   # Collective operations tests
│   ├── compilers/
│   │   ├── compiler_check.py    # Compiler availability tests
│   │   ├── optimization_levels.py # Optimization flag tests
│   │   └── vectorization.py     # Auto-vectorization tests
│   ├── gpu/
│   │   ├── cuda_tests.py        # NVIDIA CUDA tests
│   │   ├── rocm_tests.py        # AMD ROCm tests
│   │   ├── gpu_direct.py        # GPUDirect RDMA tests
│   │   └── multi_gpu.py         # Multi-GPU scaling
│   └── nvlink/
│       ├── nvlink_bandwidth.py  # NVLink bandwidth tests
│       ├── gb300_topology.py    # GB300 NVL72 topology tests
│       └── peer_access.py       # GPU peer-to-peer tests
├── benchmarks/
│   ├── hpcg/                    # HPCG benchmark
│   ├── stream/                  # STREAM memory bandwidth
│   └── hpl/                     # HPL Linpack
├── docs/
│   ├── GETTING_STARTED.md
│   ├── WRITING_TESTS.md
│   └── SYSTEM_CONFIG.md
└── README.md                    # This file
```

## Quick Start

### Installation

```bash
# Install ReFrame
pip install reframe-hpc

# Or use conda
conda install -c conda-forge reframe

# Or from source
git clone https://github.com/reframe-hpc/reframe.git
cd reframe
./bootstrap.sh
```

### Running Tests

```bash
# Clone this repository
git clone https://github.com/yourusername/reframe-hpc-examples.git
cd reframe-hpc-examples

# List available tests
reframe -c tests/ -l

# Run all tests
reframe -c tests/ -r

# Run specific test category
reframe -c tests/mpi/ -r

# Run with specific system configuration
reframe -C config/settings.py -c tests/ -r

# Run on specific partition
reframe -c tests/ --system=cluster:gpu -r
```

## Test Categories

### MPI Tests

Tests for different MPI implementations and their features:

```bash
# Test MPI implementations
reframe -c tests/mpi/mpi_flavors.py -r

# OSU micro-benchmarks
reframe -c tests/mpi/osu_benchmarks.py -r

# Collective operations
reframe -c tests/mpi/mpi_collectives.py -r
```

**Supported MPI Implementations:**
- OpenMPI
- MPICH
- Intel MPI
- Cray MPICH
- Spectrum MPI (IBM)

### Compiler Tests

Validation tests for different compiler toolchains:

```bash
# Check compiler availability
reframe -c tests/compilers/compiler_check.py -r

# Test optimization levels
reframe -c tests/compilers/optimization_levels.py -r

# Vectorization tests
reframe -c tests/compilers/vectorization.py -r
```

**Supported Compilers:**
- GCC (GNU Compiler Collection)
- Cray Programming Environment (CCE)
- NVIDIA HPC SDK (formerly PGI)
- Intel oneAPI
- AOCC (AMD Optimizing C/C++ Compiler)
- Clang/LLVM

### GPU Tests

Tests for NVIDIA CUDA and AMD ROCm platforms:

```bash
# CUDA tests
reframe -c tests/gpu/cuda_tests.py -r

# ROCm tests
reframe -c tests/gpu/rocm_tests.py -r

# Multi-GPU scaling
reframe -c tests/gpu/multi_gpu.py -r

# GPUDirect RDMA
reframe -c tests/gpu/gpu_direct.py -r
```

### NVLink Tests

Advanced tests for NVIDIA NVLink and NVLink Switch topologies:

```bash
# NVLink bandwidth
reframe -c tests/nvlink/nvlink_bandwidth.py -r

# GB300 NVL72 topology validation
reframe -c tests/nvlink/gb300_topology.py -r

# Peer-to-peer access
reframe -c tests/nvlink/peer_access.py -r
```

## NVIDIA GB300 NVL72 Configuration

The GB300 NVL72 is a rack-scale AI supercomputer featuring:

- **72 NVIDIA Blackwell Ultra GPUs**
- **36 ARM-based NVIDIA Grace CPUs**
- **NVLink 5.0**: 1.8 TB/s per GPU, 130 TB/s total
- **Topology**: 18 superchips combined via NVLink Switch
- **Performance**: 1.1 exaFLOPS FP4
- **Power**: ~120 kW per rack

### Testing GB300 NVL72

```python
# Example ReFrame test for GB300 NVL72
@rfm.simple_test
class GB300TopologyTest(rfm.RegressionTest):
    valid_systems = ['nvl72:gpu']
    valid_prog_environs = ['nvidia-hpc']
    
    @run_before('run')
    def setup_topology(self):
        self.num_gpus = 72
        self.executable = 'nvidia-smi topo -m'
    
    @sanity_function
    def validate_nvlink(self):
        return sn.assert_found(r'NV18', self.stdout)
```

## System Configuration

### Example System Definition

```python
# config/systems.py
site_configuration = {
    'systems': [
        {
            'name': 'nvl72-cluster',
            'descr': 'NVIDIA GB300 NVL72 Cluster',
            'hostnames': ['nvl72-*'],
            'partitions': [
                {
                    'name': 'gpu',
                    'descr': 'GB300 NVL72 nodes',
                    'scheduler': 'slurm',
                    'launcher': 'srun',
                    'access': ['-p gpu'],
                    'environs': ['nvidia-hpc', 'gcc'],
                    'max_jobs': 10,
                    'resources': [
                        {
                            'name': 'gres',
                            'options': ['--gres=gpu:{num_gpus}']
                        }
                    ]
                }
            ]
        }
    ],
    'environments': [
        {
            'name': 'nvidia-hpc',
            'cc': 'nvc',
            'cxx': 'nvc++',
            'ftn': 'nvfortran',
            'modules': ['nvhpc/24.1']
        },
        {
            'name': 'gcc',
            'cc': 'gcc',
            'cxx': 'g++',
            'ftn': 'gfortran',
            'modules': ['gcc/13.1.0']
        }
    ]
}
```

## Writing Custom Tests

Basic ReFrame test structure:

```python
import reframe as rfm
import reframe.utility.sanity as sn

@rfm.simple_test
class MyHPCTest(rfm.RegressionTest):
    # System and environment requirements
    valid_systems = ['cluster:gpu']
    valid_prog_environs = ['nvidia-hpc']
    
    # Source files and build system
    sourcepath = 'my_test.cu'
    build_system = 'SingleSource'
    
    # Runtime configuration
    num_tasks = 1
    num_tasks_per_node = 1
    num_gpus_per_node = 1
    
    # Hooks to customize behavior
    @run_before('compile')
    def set_compiler_flags(self):
        self.build_system.cxxflags = ['-O3', '-cuda']
    
    @run_before('run')
    def set_resources(self):
        self.job.options = ['--gres=gpu:1']
    
    # Validation
    @sanity_function
    def validate_output(self):
        return sn.assert_found(r'Test PASSED', self.stdout)
    
    # Performance metrics
    @performance_function('GB/s')
    def bandwidth(self):
        return sn.extractsingle(r'Bandwidth: (\S+)', self.stdout, 1, float)
```

## Benchmarks

### Included Benchmarks

- **STREAM**: Memory bandwidth benchmark
- **HPL (LINPACK)**: Floating-point performance
- **HPCG**: Conjugate gradient benchmark
- **OSU Micro-Benchmarks**: MPI performance
- **NCCL Tests**: Multi-GPU communication

### Running Benchmarks

```bash
# Run STREAM benchmark
reframe -c benchmarks/stream/ -r

# Run with performance reporting
reframe -c benchmarks/stream/ -r --performance-report
```

## Integration with CI/CD

Example GitHub Actions workflow:

```yaml
name: HPC Tests
on: [push, pull_request]
jobs:
  reframe-tests:
    runs-on: self-hosted
    steps:
      - uses: actions/checkout@v3
      - name: Setup ReFrame
        run: pip install reframe-hpc
      - name: Run Tests
        run: reframe -C config/settings.py -c tests/ -r
```

## Documentation

- [Getting Started Guide](docs/GETTING_STARTED.md)
- [Writing Tests Guide](docs/WRITING_TESTS.md)
- [System Configuration Guide](docs/SYSTEM_CONFIG.md)
- [Official ReFrame Documentation](https://reframe-hpc.readthedocs.io/)

## Requirements

- Python 3.8+
- ReFrame 4.0+
- HPC cluster with Slurm, PBS, or similar scheduler
- For GPU tests: NVIDIA CUDA or AMD ROCm
- For MPI tests: MPI implementation (OpenMPI, MPICH, etc.)

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Add tests with documentation
4. Submit a pull request

## References

- [ReFrame Official Documentation](https://reframe-hpc.readthedocs.io/en/stable/)
- [ReFrame GitHub Repository](https://github.com/reframe-hpc/reframe)
- [ReFrame Tutorial](https://reframe-hpc.readthedocs.io/en/stable/tutorial.html)
- [NVIDIA GB300 NVL72](https://www.nvidia.com/en-us/data-center/gb300-nvl72/)
- [ReFrame HPC Community](https://github.com/reframe-hpc)

## License

MIT License - See LICENSE file for details

## Support

For issues and questions:
- ReFrame Issues: https://github.com/reframe-hpc/reframe/issues
- Discussions: https://github.com/reframe-hpc/reframe/discussions
