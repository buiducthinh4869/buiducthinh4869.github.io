classdef MuaVu
    properties
        HeSo
    end
    methods
        function obj = MuaVu(h)
            obj.HeSo = h;
        end
        function y = sanluong(obj, x)
            y = obj.HeSo * x;
        end
    end
    enumeration
        Kho (0.6)
        Mua (1.4), BinhThuong (1)
    end
end
