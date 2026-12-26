// Rigid-body collapse of the cut orange. in: hull file, out: per-frame pos+quat (float32)
#include "btBulletDynamicsCommon.h"
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <random>
#include <cmath>
int main(int c, char** a) {
  // in out frames substeps burst up gravity seed
  FILE* f = fopen(a[1], "rb"); int n0 = atoi(a[8]); int frames = atoi(a[3]), sub = atoi(a[4]);
  float burst = atof(a[5]), up = atof(a[6]), g = atof(a[7]); std::mt19937 rng(atoi(a[8]));
  std::normal_distribution<float> N(0, 1);
  btDefaultCollisionConfiguration cfg; btCollisionDispatcher disp(&cfg); btDbvtBroadphase bp;
  btSequentialImpulseConstraintSolver sol; btDiscreteDynamicsWorld w(&disp, &bp, &sol, &cfg);
  w.setGravity(btVector3(0, 0, -g)); w.getSolverInfo().m_numIterations = n0 > 5000 ? 6 : 8;
  auto fixed = [&](btVector3 h, btVector3 p) {
    btTransform t; t.setIdentity(); t.setOrigin(p); auto* s = new btBoxShape(h); s->setMargin(0.002);
    auto* b = new btRigidBody(0, new btDefaultMotionState(t), s); b->setFriction(.95); b->setRestitution(.1); w.addRigidBody(b); };
  fixed(btVector3(3.3, 2.1, .15), btVector3(0, 0, -.15));          // cutting board
  fixed(btVector3(30, 30, 1), btVector3(0, 0, -1.32));              // counter
  int n; fread(&n, 4, 1, f); std::vector<btRigidBody*> B(n);
  for (int i = 0; i < n; i++) {
    int k; float p[3], vol; fread(p, 4, 3, f); fread(&vol, 4, 1, f); fread(&k, 4, 1, f);
    std::vector<float> v(3*k); fread(v.data(), 4, 3*k, f);
    btConvexShape* cs; if (n > 5000) {   // 10k: AABB boxes (interior pieces are exact boxes)
      btVector3 h(1e-3f, 1e-3f, 1e-3f); for (int j = 0; j < k; j++) h.setMax(btVector3(fabsf(v[3*j]), fabsf(v[3*j+1]), fabsf(v[3*j+2])));
      auto* s = new btBoxShape(h); s->setMargin(0.001); cs = s;
    } else { auto* s = new btConvexHullShape(); for (int j = 0; j < k; j++) s->addPoint(btVector3(v[3*j], v[3*j+1], v[3*j+2]), false);
    s->recalcLocalAabb(); s->setMargin(0.001); cs = s; }
    btScalar m = std::max(vol, 1e-6f)*1000; btVector3 in; cs->calculateLocalInertia(m, in);
    btTransform t; t.setIdentity(); t.setOrigin(btVector3(p[0], p[1], p[2]));
    auto* b = new btRigidBody(m, new btDefaultMotionState(t), cs, in);
    b->setFriction(.8); b->setRestitution(.12); b->setDamping(.05, .25);
    btVector3 r(p[0], p[1], p[2]-.95);
    float e = 1 + .25*N(rng);
    b->setLinearVelocity(btVector3(r.x()*burst*e + .15*N(rng), r.y()*burst*e + .15*N(rng), r.z()*burst*.5 + up*(p[2]/1.9)*e));
    b->setAngularVelocity(btVector3(N(rng), N(rng), N(rng))*1.5);
    b->setSleepingThresholds(.12, .3);
    w.addRigidBody(b); B[i] = b;
  }
  FILE* o = fopen(a[2], "wb");
  for (int fr = 0; fr < frames; fr++) {
    for (auto* b : B) { btTransform t = b->getWorldTransform(); btQuaternion q = t.getRotation(); btVector3 p = t.getOrigin();
      float d[7] = {(float)p.x(), (float)p.y(), (float)p.z(), (float)q.w(), (float)q.x(), (float)q.y(), (float)q.z()}; fwrite(d, 4, 7, o); }
    for (int s = 0; s < sub; s++) w.stepSimulation(1.f/30/sub, 0);
  }
  fclose(o); return 0;
}
