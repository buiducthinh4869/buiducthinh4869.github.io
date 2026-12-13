classdef MoHinhSolow
    % MoHinhSolow  The Solow model written as a class (classdef).
    %   m = MoHinhSolow(alpha, s, delta, n)  creates a model
    %   m.kss                                 steady-state capital (Dependent property)
    %   [k, y] = m.moPhong(k0, T)             simulates T periods
    properties
        alpha = 0.33   % capital share
        s = 0.25       % saving rate
        delta = 0.05   % depreciation
        n = 0.01       % population growth
    end
    properties (Dependent)
        kss            % steady-state capital per worker
    end
    methods
        function m = MoHinhSolow(alpha, s, delta, n)
            if nargin >= 1, m.alpha = alpha; end
            if nargin >= 2, m.s = s; end
            if nargin >= 3, m.delta = delta; end
            if nargin >= 4, m.n = n; end
        end
        function k = get.kss(m)
            k = (m.s / (m.delta + m.n))^(1 / (1 - m.alpha));
        end
        function y = sanLuong(m, k)
            y = k.^m.alpha;
        end
        function [k, y] = moPhong(m, k0, T)
            k = zeros(T, 1); k(1) = k0;
            for t = 1:T-1
                k(t+1) = (m.s*m.sanLuong(k(t)) + (1 - m.delta)*k(t)) / (1 + m.n);
            end
            y = m.sanLuong(k);
        end
        function m = doiTietKiem(m, sMoi)
            % value class: the result must be assigned, m2 = m.doiTietKiem(0.3)
            m.s = sMoi;
        end
        function c = vangGoldenRule(m)
            c = MoHinhSolow.goldenRule(m.alpha, m.delta, m.n);
        end
    end
    methods (Static)
        function c = goldenRule(alpha, delta, n)
            kg = (alpha / (delta + n))^(1 / (1 - alpha));
            c = kg^alpha - (delta + n)*kg;
        end
    end
end
