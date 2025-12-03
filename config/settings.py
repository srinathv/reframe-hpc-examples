"""
ReFrame configuration for HPC systems.

Example configuration supporting multiple systems, compilers, and schedulers.
Adapt to your specific HPC environment.
"""

site_configuration = {
    'systems': [
        {
            'name': 'generic-cluster',
            'descr': 'Generic HPC cluster',
            'hostnames': ['.*'],
            'modules_system': 'lmod',
            'partitions': [
                {
                    'name': 'cpu',
                    'descr': 'CPU nodes',
                    'scheduler': 'slurm',
                    'launcher': 'srun',
                    'access': ['-p cpu'],
                    'environs': ['gcc', 'intel', 'cray'],
                    'max_jobs': 100,
                },
                {
                    'name': 'gpu',
                    'descr': 'GPU nodes',
                    'scheduler': 'slurm',
                    'launcher': 'srun',
                    'access': ['-p gpu'],
                    'environs': ['gcc-cuda', 'nvidia-hpc'],
                    'max_jobs': 50,
                    'resources': [
                        {
                            'name': 'gres',
                            'options': ['--gres=gpu:{num_gpus}']
                        }
                    ]
                }
            ]
        },
        {
            'name': 'nvl72',
            'descr': 'NVIDIA GB300 NVL72 System',
            'hostnames': ['nvl72-.*'],
            'modules_system': 'lmod',
            'partitions': [
                {
                    'name': 'gpu',
                    'descr': 'GB300 NVL72 nodes with 72 GPUs',
                    'scheduler': 'slurm',
                    'launcher': 'srun',
                    'access': ['-p nvl72'],
                    'environs': ['nvidia-hpc', 'gcc-cuda'],
                    'max_jobs': 10,
                    'resources': [
                        {
                            'name': 'gres',
                            'options': ['--gres=gpu:{num_gpus}']
                        }
                    ],
                    'devices': [
                        {
                            'type': 'gpu',
                            'arch': 'sm_90',  # Blackwell
                            'num_devices': 72
                        }
                    ]
                }
            ]
        }
    ],
    'environments': [
        {
            'name': 'gcc',
            'cc': 'gcc',
            'cxx': 'g++',
            'ftn': 'gfortran',
        },
        {
            'name': 'intel',
            'cc': 'icx',
            'cxx': 'icpx',
            'ftn': 'ifx',
            'modules': ['intel/2024.0']
        },
        {
            'name': 'cray',
            'cc': 'cc',
            'cxx': 'CC',
            'ftn': 'ftn',
            'modules': ['PrgEnv-cray']
        },
        {
            'name': 'nvidia-hpc',
            'cc': 'nvc',
            'cxx': 'nvc++',
            'ftn': 'nvfortran',
            'modules': ['nvhpc/24.1']
        },
        {
            'name': 'gcc-cuda',
            'cc': 'gcc',
            'cxx': 'g++',
            'ftn': 'gfortran',
            'modules': ['gcc/13.1.0', 'cuda/12.3']
        },
        {
            'name': 'openmpi',
            'cc': 'mpicc',
            'cxx': 'mpic++',
            'ftn': 'mpif90',
            'modules': ['openmpi/4.1.5']
        },
        {
            'name': 'mpich',
            'cc': 'mpicc',
            'cxx': 'mpic++',
            'ftn': 'mpif90',
            'modules': ['mpich/4.1.1']
        },
        {
            'name': 'intel-mpi',
            'cc': 'mpiicc',
            'cxx': 'mpiicpc',
            'ftn': 'mpiifort',
            'modules': ['intel-mpi/2021.8']
        },
        {
            'name': 'cray-mpich',
            'cc': 'cc',
            'cxx': 'CC',
            'ftn': 'ftn',
            'modules': ['cray-mpich/8.1.25']
        }
    ],
    'logging': [
        {
            'level': 'debug',
            'handlers': [
                {
                    'type': 'file',
                    'name': 'reframe.log',
                    'level': 'debug',
                    'format': '[%(asctime)s] %(levelname)s: %(message)s',
                    'append': False
                },
                {
                    'type': 'stream',
                    'name': 'stdout',
                    'level': 'info',
                    'format': '%(message)s'
                }
            ],
            'handlers_perflog': [
                {
                    'type': 'filelog',
                    'prefix': '%(check_system)s/%(check_partition)s',
                    'level': 'info',
                    'format': (
                        '%(check_job_completion_time)s|reframe %(version)s|'
                        '%(check_info)s|jobid=%(check_jobid)s|'
                        '%(check_perf_var)s=%(check_perf_value)s|'
                        'ref=%(check_perf_ref)s '
                        '(l=%(check_perf_lower_thres)s, '
                        'u=%(check_perf_upper_thres)s)|'
                        '%(check_perf_unit)s'
                    ),
                    'append': True
                }
            ]
        }
    ],
    'general': [
        {
            'check_search_path': ['tests'],
            'check_search_recursive': True,
            'report_file': 'reports/run-report-{sessionid}.json',
        }
    ]
}
