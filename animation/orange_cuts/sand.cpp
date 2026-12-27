// Granular collapse for 1M-10M pieces: MPM (Drucker-Prager sand, APIC) on carrier particles; every real piece is advected by the grid.
// usage: sand op.bin(float32 xyz, world) out_dir frames burst up gravity radius seed ncarrier cull
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <random>
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <omp.h>
#include <string>
typedef float f; struct V { f x, y, z; };
static const f H = .05f, IH = 1/H; static const f O[3] = {-4.6f, -4.0f, -.48f}; static const int NX = 184, NY = 160, NZ = 58;
static inline int ID(int i, int j, int k) { return (i*NY+j)*NZ+k; }
static void eig(const f b[6], f l[3], f Q[3][3]) {     // Jacobi, symmetric xx yy zz xy xz yz
  double A[3][3] = {{b[0], b[3], b[4]}, {b[3], b[1], b[5]}, {b[4], b[5], b[2]}}, q[3][3] = {{1, 0, 0}, {0, 1, 0}, {0, 0, 1}};
  for (int s = 0; s < 5; s++) { double off = A[0][1]*A[0][1]+A[0][2]*A[0][2]+A[1][2]*A[1][2]; if (off < 1e-14) break;
    for (int p = 0; p < 2; p++) for (int r = p+1; r < 3; r++) { if (fabs(A[p][r]) < 1e-12) continue;
      double t = (A[r][r]-A[p][p])/(2*A[p][r]); t = (t >= 0 ? 1 : -1)/(fabs(t)+sqrt(t*t+1)); double c = 1/sqrt(t*t+1), n = t*c;
      for (int k = 0; k < 3; k++) { double x = A[k][p], y = A[k][r]; A[k][p] = c*x-n*y; A[k][r] = n*x+c*y; }
      for (int k = 0; k < 3; k++) { double x = A[p][k], y = A[r][k]; A[p][k] = c*x-n*y; A[r][k] = n*x+c*y; }
      for (int k = 0; k < 3; k++) { double x = q[k][p], y = q[k][r]; q[k][p] = c*x-n*y; q[k][r] = n*x+c*y; } } }
  for (int i = 0; i < 3; i++) { l[i] = A[i][i]; for (int j = 0; j < 3; j++) Q[i][j] = q[i][j]; } }
static inline f ground(f x, f y) { return (fabsf(x) < 3.3f && fabsf(y) < 2.1f) ? 0.f : -.32f; }
struct P { V x, v; f C[9], b[6]; };
static inline void wts(f d, f w[3]) { w[0] = .5f*(1.5f-d)*(1.5f-d); w[1] = .75f-(d-1)*(d-1); w[2] = .5f*(d-.5f)*(d-.5f); }
int main(int c, char** a) {
  FILE* in = fopen(a[1], "rb"); fseek(in, 0, SEEK_END); size_t N = ftell(in)/12; rewind(in); std::vector<V> X(N), U(N); fread(X.data(), 12, N, in); fclose(in);
  int frames = atoi(a[3]); f burst = atof(a[4]), up = atof(a[5]), g = atof(a[6]), rad = atof(a[7]); std::mt19937 rng(atoi(a[8])); size_t M = atoi(a[9]); int cull = atoi(a[10]);
  std::normal_distribution<f> G(0, 1); std::uniform_int_distribution<size_t> UI(0, N-1);
  f side = rad/.62f, vol = side*side*side*N/M; const f E = 500, nu = .25, mu = E/(2*(1+nu)), lam = E*nu/((1+nu)*(1-2*nu)); const f sf = sinf(33*M_PI/180), al = sqrtf(2/3.f)*2*sf/(3-sf);
  f wob[6]; for (f& w : wob) w = 6.28f*(rng()%1000)/1000.f;
  auto v0 = [&](V p) { f z = p.z-.78f, r = sqrtf(.35f*p.x*p.x+p.y*p.y+z*z)/.8f;      // burst: outward + lumpy turbulence so the skin tears open
    f k = burst*(1+.45f*sinf(3.1f*p.x+wob[0])*cosf(4.3f*p.y+wob[1])), T = .55f*burst*(.4f+r);
    f n1 = sinf(9*p.x+5*z+wob[2])*cosf(8*p.y+wob[3]), n2 = sinf(8*z+6*p.x+wob[4])*cosf(10*p.x-5*p.y+wob[5]), n3 = sinf(11*p.y+wob[1])*cosf(9*p.x+7*z+wob[0]);
    return V{p.x*k*.5f+T*n1, p.y*k*1.1f+T*n2, z*k*1.1f+up*(.35f+.65f*p.z/1.56f)+T*n3}; };
  std::vector<P> Q(M), T(M); for (auto& q : Q) { q.x = X[UI(rng)]; q.x.x += side*.3f*G(rng); q.v = v0(q.x); memset(q.C, 0, 36); q.b[0] = q.b[1] = q.b[2] = 1; q.b[3] = q.b[4] = q.b[5] = 0; }
  #pragma omp parallel for
  for (size_t i = 0; i < N; i++) U[i] = v0(X[i]);
  std::vector<f> m(NX*NY*NZ); std::vector<V> v(NX*NY*NZ); const f dt0 = 4.4e-4f; int sub = (int)ceilf(1.f/30/dt0); f dt = 1.f/30/sub;
  std::vector<int> cnt(NX+1); int B0[3] = {0, 0, 0}, B1[3] = {NX, NY, NZ};      // active box
  auto clear = [&] {
    #pragma omp parallel for schedule(static)
    for (int i = B0[0]; i < B1[0]; i++) for (int j = B0[1]; j < B1[1]; j++) { memset(&m[ID(i, j, B0[2])], 0, 4*(B1[2]-B0[2])); memset(&v[ID(i, j, B0[2])], 0, 12*(B1[2]-B0[2])); } };
  auto cell = [&](f p, int d) { return (int)((p-O[d])*IH-.5f); };
  for (int fr = 0; fr < frames; fr++) {
    // ---- write visible pieces ----
    { const f h = cull ? .035f : 10.f; const int nx = 9.2f/h+1, ny = 8/h+1, nz = 3/h+1; std::vector<uint8_t> vis; std::vector<int> oc;
      std::vector<uint32_t> id; id.reserve(N/3);
      if (cull) { oc.assign((size_t)nx*ny*nz, 0); auto cl = [&](V p) { int i = std::clamp((int)((p.x-O[0])/h), 0, nx-1), j = std::clamp((int)((p.y-O[1])/h), 0, ny-1), k = std::clamp((int)((p.z-O[2])/h), 0, nz-1); return ((size_t)i*ny+j)*nz+k; };
        for (size_t i = 0; i < N; i++) oc[cl(X[i])]++;
        int full = .42f*h*h*h/(side*side*side); vis.assign(oc.size(), 1);
        #pragma omp parallel for
        for (int i = 2; i < nx-2; i++) for (int j = 2; j < ny-2; j++) for (int k = 0; k < nz-2; k++) { bool in = true;      // hidden if two full voxels cover it on every open side
          for (int q = -2; q <= 2 && in; q++) { in &= oc[((size_t)(i+q)*ny+j)*nz+k] > full && oc[((size_t)i*ny+j+q)*nz+k] > full; if (q >= 0) in &= oc[((size_t)i*ny+j)*nz+k+q] > full; }
          for (int s = 0; s < 4 && in; s++) in &= oc[((size_t)(i+(s&1 ? 1 : -1))*ny+j+(s&2 ? 1 : -1))*nz+k+1] > full;
          if (in) vis[((size_t)i*ny+j)*nz+k] = 0; }
        for (size_t i = 0; i < N; i++) if (vis[cl(X[i])]) id.push_back(i);
      } else { id.resize(N); for (size_t i = 0; i < N; i++) id[i] = i; }
      char nm[500]; sprintf(nm, "%s/%03d.bin", a[2], fr); FILE* o = fopen(nm, "wb"); int n = id.size(); fwrite(&n, 4, 1, o); std::vector<uint16_t> b(3*(size_t)n);
      for (int i = 0; i < n; i++) { V p = X[id[i]]; b[3*i] = std::clamp((p.x+5)*6553.f, 0.f, 65535.f); b[3*i+1] = std::clamp((p.y+5)*6553.f, 0.f, 65535.f); b[3*i+2] = std::clamp((p.z+5)*6553.f, 0.f, 65535.f); }
      fwrite(b.data(), 2, b.size(), o); fwrite(id.data(), 4, n, o); fclose(o);
      if (fr%10 == 0) { double sz = 0; for (auto& q : Q) sz += q.x.z; printf("frame %d visible %d mean z %.3f\n", fr, n, sz/M); fflush(stdout); } }
    if (fr == frames-1) break;
    for (int s = 0; s < sub; s++) {
      if (s%12 == 0) { std::fill(cnt.begin(), cnt.end(), 0); for (auto& q : Q) cnt[cell(q.x.x, 0)+1]++; for (int i = 0; i < NX; i++) cnt[i+1] += cnt[i]; auto c2 = cnt; for (auto& q : Q) T[c2[cell(q.x.x, 0)]++] = q; Q.swap(T);
        clear(); int l[3] = {NX, NY, NZ}, u[3] = {0, 0, 0}; for (auto& q : Q) { int k[3] = {cell(q.x.x, 0), cell(q.x.y, 1), cell(q.x.z, 2)}; for (int d = 0; d < 3; d++) { l[d] = std::min(l[d], k[d]); u[d] = std::max(u[d], k[d]); } }
        int nn[3] = {NX, NY, NZ}; for (int d = 0; d < 3; d++) { B0[d] = std::max(0, l[d]-3); B1[d] = std::min(nn[d], u[d]+6); } }
      clear();
      // buckets may drift by one cell between sorts -> 5-colouring keeps writes disjoint
      for (int col = 0; col < 5; col++)
        #pragma omp parallel for schedule(dynamic, 1)
        for (int bx = col; bx < NX; bx += 5) for (int n = cnt[bx]; n < cnt[bx+1]; n++) { P& p = Q[n]; f l[3], R[3][3]; eig(p.b, l, R); f e[3] = {.5f*logf(std::max(l[0], 1e-4f)), .5f*logf(std::max(l[1], 1e-4f)), .5f*logf(std::max(l[2], 1e-4f))};
          f tr = e[0]+e[1]+e[2], d[3] = {e[0]-tr/3, e[1]-tr/3, e[2]-tr/3}, dn = sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2])+1e-12f; bool ch = true;
          if (tr >= 0) e[0] = e[1] = e[2] = 0; else { f y = dn+(3*lam+2*mu)/(2*mu)*tr*al; if (y > 0) for (int i = 0; i < 3; i++) e[i] -= y*d[i]/dn; else ch = false; }
          if (ch) { f z[3] = {expf(2*e[0]), expf(2*e[1]), expf(2*e[2])}; auto S = [&](int i, int j) { return R[i][0]*z[0]*R[j][0]+R[i][1]*z[1]*R[j][1]+R[i][2]*z[2]*R[j][2]; }; f nb[6] = {S(0, 0), S(1, 1), S(2, 2), S(0, 1), S(0, 2), S(1, 2)}; memcpy(p.b, nb, 24); }
          tr = e[0]+e[1]+e[2]; f t[3] = {2*mu*e[0]+lam*tr, 2*mu*e[1]+lam*tr, 2*mu*e[2]+lam*tr}; auto S = [&](int i, int j) { return R[i][0]*t[0]*R[j][0]+R[i][1]*t[1]*R[j][1]+R[i][2]*t[2]*R[j][2]; };
          f k = -dt*vol*4*IH*IH, A[9] = {k*S(0, 0), k*S(0, 1), k*S(0, 2), k*S(0, 1), k*S(1, 1), k*S(1, 2), k*S(0, 2), k*S(1, 2), k*S(2, 2)}; for (int i = 0; i < 9; i++) A[i] += vol*p.C[i];
          int I = cell(p.x.x, 0), J = cell(p.x.y, 1), K = cell(p.x.z, 2); f fx = (p.x.x-O[0])*IH-I, fy = (p.x.y-O[1])*IH-J, fz = (p.x.z-O[2])*IH-K, wx[3], wy[3], wz[3]; wts(fx, wx); wts(fy, wy); wts(fz, wz);
          for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) for (int q = 0; q < 3; q++) { f w = wx[i]*wy[j]*wz[q], X_ = (i-fx)*H, Y = (j-fy)*H, Z = (q-fz)*H; int id = ID(I+i, J+j, K+q); m[id] += w*vol;
            v[id].x += w*(vol*p.v.x+A[0]*X_+A[1]*Y+A[2]*Z); v[id].y += w*(vol*p.v.y+A[3]*X_+A[4]*Y+A[5]*Z); v[id].z += w*(vol*p.v.z+A[6]*X_+A[7]*Y+A[8]*Z); } }
      #pragma omp parallel for schedule(static)
      for (int i = B0[0]; i < B1[0]; i++) for (int j = B0[1]; j < B1[1]; j++) { f gz = ground(O[0]+i*H, O[1]+j*H); for (int k = B0[2]; k < B1[2]; k++) { int id = ID(i, j, k); if (m[id] <= 0) continue; V& u = v[id]; f im = 1/m[id]; u.x *= im; u.y *= im; u.z = u.z*im-g*dt;
        if (O[2]+k*H <= gz+.5f*H && u.z < 0) { f dv = -u.z, vt = sqrtf(u.x*u.x+u.y*u.y)+1e-9f, s_ = std::max(0.f, 1-.62f*dv/vt); u.z = 0; u.x *= s_; u.y *= s_; }
        if (i < 3 || i > NX-4) u.x = 0; if (j < 3 || j > NY-4) u.y = 0; } }
      #pragma omp parallel for schedule(static)
      for (size_t n = 0; n < M; n++) { P& p = Q[n]; int I = cell(p.x.x, 0), J = cell(p.x.y, 1), K = cell(p.x.z, 2); f fx = (p.x.x-O[0])*IH-I, fy = (p.x.y-O[1])*IH-J, fz = (p.x.z-O[2])*IH-K, wx[3], wy[3], wz[3]; wts(fx, wx); wts(fy, wy); wts(fz, wz); V u{0, 0, 0}; f C[9] = {0};
        for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) for (int q = 0; q < 3; q++) { f w = wx[i]*wy[j]*wz[q]; V& k = v[ID(I+i, J+j, K+q)]; u.x += w*k.x; u.y += w*k.y; u.z += w*k.z; f r[3] = {i-fx, j-fy, q-fz}; for (int b = 0; b < 3; b++) { C[b] += 4*IH*w*k.x*r[b]; C[3+b] += 4*IH*w*k.y*r[b]; C[6+b] += 4*IH*w*k.z*r[b]; } }
        p.v = u; memcpy(p.C, C, 36); p.x.x = std::clamp(p.x.x+dt*u.x, O[0]+3*H, O[0]+(NX-4)*H); p.x.y = std::clamp(p.x.y+dt*u.y, O[1]+3*H, O[1]+(NY-4)*H); p.x.z = std::clamp(p.x.z+dt*u.z, O[2]+2*H, O[2]+(NZ-4)*H);
        f F[9] = {1+dt*C[0], dt*C[1], dt*C[2], dt*C[3], 1+dt*C[4], dt*C[5], dt*C[6], dt*C[7], 1+dt*C[8]}, B[9] = {p.b[0], p.b[3], p.b[4], p.b[3], p.b[1], p.b[5], p.b[4], p.b[5], p.b[2]}, t[9];
        for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) t[3*i+j] = F[3*i]*B[j]+F[3*i+1]*B[3+j]+F[3*i+2]*B[6+j]; auto Y = [&](int i, int j) { return t[3*i]*F[3*j]+t[3*i+1]*F[3*j+1]+t[3*i+2]*F[3*j+2]; };
        p.b[0] = Y(0, 0); p.b[1] = Y(1, 1); p.b[2] = Y(2, 2); p.b[3] = Y(0, 1); p.b[4] = Y(0, 2); p.b[5] = Y(1, 2); }
      // ---- carry every real piece along ----
      const int EV = 14; if (s%EV == EV-1 || s == sub-1) { f D = dt*(s%EV+1); f me = vol*.02f;
        #pragma omp parallel for schedule(static)
        for (size_t n = 0; n < N; n++) { V& x = X[n]; V& u = U[n]; f px = (x.x-O[0])*IH, py = (x.y-O[1])*IH, pz = (x.z-O[2])*IH; int I = px, J = py, K = pz;
          if (I < 1 || J < 1 || K < 0 || I > NX-3 || J > NY-3 || K > NZ-3) { u.z -= g*D; } else { f fx = px-I, fy = py-J, fz = pz-K, W = 0; V r{0, 0, 0};
            for (int q = 0; q < 8; q++) { int i = q&1, j = q>>1&1, k = q>>2; int id = ID(I+i, J+j, K+k); if (m[id] < me) continue; f w = (i ? fx : 1-fx)*(j ? fy : 1-fy)*(k ? fz : 1-fz); r.x += w*v[id].x; r.y += w*v[id].y; r.z += w*v[id].z; W += w; }
            if (W > .3f) { u.x = r.x/W; u.y = r.y/W; u.z = r.z/W; uint32_t h = (uint32_t)n*2654435761u+(fr*131+s)*7919u; h ^= h>>15; h *= 2246822519u; h ^= h>>13; f sp = .30f*sqrtf(u.x*u.x+u.y*u.y+u.z*u.z);   // grain-scale scatter
              u.x += sp*((h&1023)/511.f-1); u.y += sp*((h>>10&1023)/511.f-1); u.z += sp*((h>>20&1023)/511.f-1); } else u.z -= g*D; }
          x.x += D*u.x; x.y += D*u.y; x.z += D*u.z; f gz = ground(x.x, x.y)+rad*.9f; if (x.z < gz) { if (gz-x.z < .2f || gz < 0) x.z = gz; u.z = 0; u.x *= .6f; u.y *= .6f; } } }
    }
  }
}
