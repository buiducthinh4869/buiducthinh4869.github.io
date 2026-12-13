function cf_thrower(kind)
%CF_THROWER nem loi voi identifier
switch kind
  case 1
    error('cf:one', 'Loi so %d', 1);
  case 2
    error('cf:two:sub', 'Loi hai');
  otherwise
    x = [1 2 3];
    y = x(5); %#ok<NASGU>
end
end
