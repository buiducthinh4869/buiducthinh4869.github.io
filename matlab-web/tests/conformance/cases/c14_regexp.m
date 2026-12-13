% strsplit/strjoin, regexp, regexprep
%% split
emit('strsplit', strsplit('a,b,,c', ','))
emit('strsplit_ws', strsplit('a b  c'))
emit('strjoin', strjoin({'x', 'y', 'z'}, '-'))
emit('strjoin_def', strjoin({'x', 'y'}))
[tok, rest] = strtok('  hello world');
emit('strtok_t', tok)
emit('strtok_r', rest)
emit('fliplr_s', fliplr('abc'))
%% regexp
emit('rx_match', regexp('ab12cd345', '\d+', 'match'))
emit('rx_start', regexp('ab12cd345', '\d+'))
[s1, e1] = regexp('ab12cd345', '\d+');
emit('rx_end', e1)
emit('rx_tok', regexp('x=1, y=22', '(\w)=(\d+)', 'tokens'))
emit('rx_names', regexp('key=val', '(?<k>\w+)=(?<v>\w+)', 'names'))
emit('rx_split', regexp('a1b22c', '\d+', 'split'))
emit('rx_once', regexp('ab12cd345', '\d+', 'match', 'once'))
emit('rx_once_none', regexp('abc', '\d+', 'match', 'once'))
emit('rx_tok_once', regexp('x=1', '(\w)=(\d)', 'tokens', 'once'))
emit('rx_rep', regexprep('hello world', 'o', '0'))
emit('rx_rep_tok', regexprep('john smith', '(\w+) (\w+)', '$2 $1'))
emit('rx_rep_case', regexprep('ABC', 'b', 'x', 'ignorecase'))
emit('rx_rep_once', regexprep('aaa', 'a', 'b', 'once'))
emit('regexpi', regexpi('ABC', 'b', 'match'))
emit('rx_nomatch', regexp('abc', '\d', 'match'))
emit('rx_lookahead', regexp('a1b2c3', '[a-z](?=\d)', 'match'))
emit('rx_lazy', regexp('<a><b>', '<.*?>', 'match'))
emit('rx_anchor', regexp('abc', '^a', 'start'))
emit('rx_alt', regexp('cat dog cow', 'cat|cow', 'match'))
emit('rx_tokext', regexp('2024-01-15', '(\d+)-(\d+)-(\d+)', 'tokenExtents'))
%% rxcell
emit('rx_cell_in', regexp({'a1', 'b'}, '\d', 'match'))
emit('rx_rep_vec', regexprep({'aa', 'ba'}, 'a', 'x'))
%% rxmore
emit('rx_rep_empty', regexprep('abc', 'z', 'y'))
emit('rx_split_none', regexp('abc', ',', 'split'))
emit('strsplit_multi', strsplit('a-b_c', {'-', '_'}))
