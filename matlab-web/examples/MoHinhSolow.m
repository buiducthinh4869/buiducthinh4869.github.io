classdef MoHinhSolow
    % MoHinhSolow  Mô hình Solow viết theo kiểu hướng đối tượng (classdef).
    %   m = MoHinhSolow(alpha, s, delta, n)  tạo một mô hình
    %   m.kss                                 vốn trạng thái dừng (thuộc tính Dependent)
    %   [k, y] = m.moPhong(k0, T)             mô phỏng T kỳ
    properties
        alpha = 0.33   % tỷ trọng vốn
        s = 0.25       % tỷ lệ tiết kiệm
        delta = 0.05   % khấu hao
        n = 0.01       % tăng dân số
    end
    properties (Dependent)
        kss            % vốn bình quân lao động ở trạng thái dừng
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
            % lớp giá trị (value class): phải gán lại kết quả, m2 = m.doiTietKiem(0.3)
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
