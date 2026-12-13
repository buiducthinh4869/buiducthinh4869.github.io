% Ham ma tran
%% basics
A = [4 -2 1; 3 6 -4; 2 1 8];
emit('inv_tol', inv(A))
emit('det_tol', det(A))
emit('rank', rank(A))
emit('rank_def', rank([1 2; 2 4]))
emit('trace', trace(A))
emit('kron', kron([1 2; 3 4], [1 1]))
emit('norm2_tol', norm(A))
emit('norm1', norm(A, 1))
emit('normInf', norm(A, Inf))
emit('normfro_tol', norm(A, 'fro'))
emit('normvec_tol', norm([3 4]))
emit('normvec1', norm([3 -4], 1))
emit('normvecInf', norm([3 -4], Inf))
emit('cond_tol', cond(A))
emit('cond1_tol', cond(A, 1))
emit('pinv_tol', pinv([1 2; 3 4; 5 6]))
emit('pinv_sing_tol', pinv([1 2; 2 4]))
emit('dot', dot([1 2 3], [4 5 6]))
emit('cross', cross([1 0 0], [0 1 0]))
emit('expm_tol', expm([0 1; -1 0]))
emit('expm2_tol', expm([1 2; 0 3]))
emit('logm_tol', logm([2 0; 0 3]))
emit('sqrtm_tol', sqrtm([4 0; 0 9]))
emit('inv_sing', inv([1 2; 2 4]))
%% eig
S = [2 1 0; 1 3 1; 0 1 4];
e = eig(S);
emit('eig_sym_tol', sort(e))
[V, D] = eig(S);
emit('eig_res', norm(S*V - V*D) < 1e-10)
emit('eig_orth', norm(V'*V - eye(3)) < 1e-10)
N = [1 2; 3 4];
emit('eig_ns_tol', sort(eig(N)))
R = [0 -1; 1 0];
ec = eig(R);
emit('eig_cx_tol', sort(imag(ec)))
emit('eig_cx_re_tol', real(ec))
[V2, D2] = eig(N);
emit('eig_ns_res', norm(N*V2 - V2*D2) < 1e-10)
emit('eig_gen_tol', sort(eig([2 0; 0 3], [1 0; 0 2])))
emit('eig_size', size(eig(magic(4))))
%% factor
P = [4 2 2; 2 5 3; 2 3 6];
Rc = chol(P);
emit('chol_tol', Rc)
emit('chol_rec', norm(Rc'*Rc - P) < 1e-12)
[Rc2, p] = chol([1 2; 2 1]);
emit('chol_p', p)
[L, U, Pm] = lu(A);
emit('lu_L_tol', L)
emit('lu_U_tol', U)
emit('lu_P', Pm)
[L2, U2] = lu(A);
emit('lu2_rec', norm(L2*U2 - A) < 1e-12)
[Q, Rq] = qr(A);
emit('qr_rec', norm(Q*Rq - A) < 1e-12)
emit('qr_orth', norm(Q'*Q - eye(3)) < 1e-12)
emit('qr_absdiag_tol', abs(diag(Rq)))
[Q0, R0] = qr([1 2; 3 4; 5 6], 0);
emit('qr_econ_size', [size(Q0) size(R0)])
emit('qr_econ_rec', norm(Q0*R0 - [1 2; 3 4; 5 6]) < 1e-12)
emit('svd_tol', svd(A))
emit('svd_rect_tol', svd([1 2; 3 4; 5 6]))
[U3, S3, V3] = svd([1 2; 3 4; 5 6]);
emit('svd_sizes', [size(U3) size(S3) size(V3)])
emit('svd_rec', norm(U3*S3*V3' - [1 2; 3 4; 5 6]) < 1e-12)
[U4, S4, V4] = svd([1 2; 3 4; 5 6], 'econ');
emit('svd_econ_sizes', [size(U4) size(S4) size(V4)])
%% nullorth
Z = [1 2 3; 2 4 6];
Nz = null(Z);
emit('null_size', size(Nz))
emit('null_prop', norm(Z*Nz) < 1e-12)
emit('null_orth', norm(Nz'*Nz - eye(2)) < 1e-12)
Oz = orth(Z);
emit('orth_size', size(Oz))
emit('orth_prop', norm(Oz'*Oz - 1) < 1e-12)
emit('null_full', size(null(eye(2))))
%% solve
b = [1; 2; 3];
emit('mldiv_sq_tol', A \ b)
emit('linsolve_tol', linsolve(A, b))
emit('mldiv_over_tol', [1 1; 1 2; 1 3] \ [1; 2; 2])
emit('mrdiv_tol', [1 2 3] / A)
emit('mldiv_tri_tol', triu(A) \ b)
emit('mldiv_multi_tol', A \ [b 2*b])
emit('mldiv_diag', diag([2 4]) \ [2; 4])
emit('mldiv_sc', 4 \ 8)
