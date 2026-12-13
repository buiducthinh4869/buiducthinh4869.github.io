import sys; sys.path.insert(0, '/home/claude/matlab-web/tests'); import runm
out, _ = runm.run_project({'rep_pkg/code/main_file.m': "x = load_data();\nd = readmatrix('d.csv');\nassert(sum(x) == 6 && isequal(d, [1 2; 3 4]))\n",
    'rep_pkg/code/load_data.m': 'function x = load_data()\nx = [1 2 3];\nend\n', 'rep_pkg/code/d.csv': '1,2\n3,4\n'},
    "old = cd('rep_pkg/code'); assert(strcmp(pwd, '/EconLab Drive/rep_pkg/code') && strcmp(old, '/EconLab Drive'))\nmain_file\ncd ../..\nassert(strcmp(pwd, '/EconLab Drive'))\ntry, cd nowhere, error('x'), catch e, assert(contains(e.message, 'nowhere')), end\ndisp('CWD OK')")
assert 'CWD OK' in out, out[-600:]
print('CWD OK')
