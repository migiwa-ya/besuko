#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <utility>
#include <vector>
using namespace std;
const double pi = acos(-1), T = 2 * pi;
struct V {
  double x = 0, y = 0, z = 0;
  V operator+(V b) const { return {x + b.x, y + b.y, z + b.z}; }
  V operator-(V b) const { return {x - b.x, y - b.y, z - b.z}; }
  V operator*(double a) const { return {x * a, y * a, z * a}; }
  double dot(V b) { return x * b.x + y * b.y + z * b.z; }
  V cross(V b) { return {y * b.z - z * b.y, z * b.x - x * b.z, x * b.y - y * b.x}; }
  double len() { return sqrt(dot(*this)); }
  V unit() { return *this * (1 / len()); }
};
V X{1}, Y{0, 1}, Z{0, 0, 1};
V R(double a) { return X * cos(a) + Z * sin(a); }
using P = vector<V>;
using L = vector<int>;
int N;
int v(V p) {
  printf("v %.5f %.5f %.5f\n", p.x, p.y, p.z);
  return ++N;
}
void f(int a, int b, int c, int d = 0) {
  if (d)
    printf("f %d %d %d %d\n", a, b, c, d);
  else
    printf("f %d %d %d\n", a, b, c);
}
void linkL(L a, L b) {
  for (int i = 0, j = a.size() - 1; i < a.size(); j = i++)
    f(a[j], a[i], b[i], b[j]);
}
void cap(L a, bool flip) {
  if (flip)
    reverse(a.begin(), a.end());
  for (int i = 2; i < a.size(); i++)
    f(a[0], a[i - 1], a[i]);
}
L loop(P p) {
  L a;
  for (auto q : p)
    a.push_back(v(q));
  return a;
}
void skin(vector<L> l, bool closed = false) {
  for (int i = 1; i < l.size(); i++)
    linkL(l[i - 1], l[i]);
  if (closed)
    linkL(l.back(), l.front());
  else
    cap(l.front(), 1), cap(l.back(), 0);
}
V perp(V w) { return (abs(w.y) < .94 ? Y : Z).cross(w).unit(); }
// Revolution profile entries give axial distance and radius in millimetres.
void lathe(V c, V w, vector<pair<double, double>> profile, int n = 24, bool closed = false) {
  w = w.unit();
  V u = perp(w), b = w.cross(u);
  vector<L> l;
  for (auto [h, r] : profile) {
    P p;
    for (int i = 0; i < n; i++) {
      double a = T * i / n;
      p.push_back(c + w * h + (u * cos(a) + b * sin(a)) * r);
    }
    l.push_back(loop(p));
  }
  skin(l, closed);
}
void rod(V a, V b, double r, int n = 16, double bevel = 0) {
  double d = (b - a).len(), e = min({bevel, d * .4, r * .8});
  if (e)
    lathe(a, b - a,
          {{0, r - e},
           {e * .3, r - e * .3},
           {e, r},
           {d - e, r},
           {d - e * .3, r - e * .3},
           {d, r - e}},
          n);
  else
    lathe(a, b - a, {{0, r}, {d, r}}, n);
}
void ax(V c, V w, double a, double b, double r, int n = 20, double e = 1) {
  rod(c + w * a, c + w * b, r, n, e);
}
void ball(V c, double r, int n = 16) {
  vector<pair<double, double>> p;
  for (int i = -5; i <= 5; i++) {
    double a = i * pi / 11;
    p.push_back({r * sin(a), r * cos(a)});
  }
  lathe(c, Z, p, n);
}
// Cubic Hermite interpolation with Catmull-Rom tangents.
P smooth(P p, int k) {
  P q;
  for (int i = 1; i < p.size(); i++) {
    V a = p[i - 1], b = p[i], u = (b - p[max(0, i - 2)]) * .5,
      w = (p[min(int(p.size() - 1), i + 1)] - a) * .5;
    for (int j = 0; j < k; j++) {
      double t = double(j) / k;
      q.push_back(a + (u + ((b - a) * 3 - u * 2 - w + ((a - b) * 2 + u + w) * t) * t) * t);
    }
  }
  q.push_back(p.back());
  return q;
}
// Project the preceding cross-section basis onto the next normal plane.
void tube(P p, double r, int n = 14, int k = 6, double end = 0) {
  p = smooth(p, k);
  vector<L> l;
  V u = perp((p[1] - p[0]).unit());
  for (int i = 0; i < p.size(); i++) {
    V w = (p[min(int(p.size() - 1), i + 1)] - p[max(i - 1, 0)]).unit(), b = w.cross(u).unit();
    u = b.cross(w);
    P q;
    for (int j = 0; j < n; j++) {
      double a = T * j / n;
      q.push_back(p[i] +
                  (u * cos(a) + b * sin(a)) * (r + (end ? end - r : 0) * i / (p.size() - 1)));
    }
    l.push_back(loop(q));
  }
  skin(l);
}
void box(V c, V u, V w, double a, double b, double h, double r, double e = 1) {
  V t = u.cross(w);
  vector<L> l;
  for (auto [z, d] : vector<pair<double, double>>{{-h, e}, {-h + e, 0}, {h - e, 0}, {h, e}}) {
    P p;
    for (int i = 0; i < 4; i++)
      for (int j = 0; j <= 4; j++) {
        double g = (i + j * .25) * pi / 2;
        p.push_back(c + t * z + u * ((i == 0 || i == 3 ? a - r : r - a) + (r - d) * cos(g)) +
                    w * ((i < 2 ? b - r : r - b) + (r - d) * sin(g)));
      }
    l.push_back(loop(p));
  }
  skin(l);
}
// Rear axle, front axle, bottom bracket, seat lug and head lug.
V A{0, 0, 350}, B{1208, 0, 350}, C{546, 0, 287}, S{324, 0, 773}, H{1045, 0, 795},
    D = V{-.242, 0, .970}.unit(), U = (S - C + X * 46).unit();
void wheel(V c, bool rear) {
  vector<pair<double, double>> p;
  for (int j = 0; j < 24; j++) {
    double a = T * j / 24;
    p.push_back({20 * sin(a), 332 + 18 * cos(a)});
  }
  lathe(c, Y, p, 160, true);
  lathe(c, Y,
        {{-12, 298},
         {-15, 300},
         {-16, 312},
         {-14, 315},
         {14, 315},
         {16, 312},
         {15, 300},
         {12, 298},
         {9, 297},
         {-9, 297}},
        144, true);
  for (int s : {-1, 1}) {
    V y = Y * s;
    if (s == 1)
      ax(c, Y, -49, 49, 16, 32);
    ax(c, y, 30, 36, 32, 44);
    ax(c, y, 36, 46, 21);
    ax(c, y, 46, 65, 11);
    ax(c, y, 61, 66, 15);
    ax(c, y, 66, 76, 12, 6, 1.2);
    ax(c, y, 76, 81, 8);
    ax(c, y, 80, 82, 6);
    for (int i = 0; i < (rear ? 15 : 17); i++) {
      double a = T * (2 * i + (s == 1)) / (rear ? 30 : 34) + (rear ? .114 : .005),
             b = a + (i % 2 ? 1 : -1) * .68;
      V q = c + R(a) * 298, t = c + R(b) * 27 + y * 35;
      rod(t, q, 1.24, 10);
      rod(q, q + (t - q).unit() * 11, 2.35, 9);
      ax(t, y, -2, 4, 2.6, 10, .8);
    }
  }
  double lo = rear ? -.17 : 1.31, hi = rear ? 3.10 : 3.38;
  vector<L> l;
  for (int i = 0; i <= 90; i++) {
    double a = lo + (hi - lo) * i / 90;
    P q;
    for (int j = 0; j <= 16; j++) {
      double t = 1.16 * (j - 8) / 8;
      q.push_back(c + R(a) * (332 + 34 * cos(t)) + Y * (34 * sin(t)));
    }
    for (int j = 16; j >= 0; j--) {
      double t = 1.16 * (j - 8) / 8;
      q.push_back(c + R(a) * (332 + 30 * cos(t)) + Y * (30 * sin(t)));
    }
    l.push_back(loop(q));
  }
  for (int i = 1; i < l.size(); ++i)
    linkL(l[i - 1], l[i]);
  for (int i = 0; i < 16; i++) {
    auto &a = l.front(), &b = l.back();
    f(a[i + 1], a[i], a[33 - i], a[32 - i]);
    f(b[i], b[i + 1], b[32 - i], b[33 - i]);
  }
  for (int s : {-1, 1}) {
    P lip;
    for (int j = 0; j <= 90; j++)
      lip.push_back(c + R(lo + (hi - lo) * j / 90) * (332 + 32 * cos(1.16)) +
                    Y * (s * 32 * sin(1.16)));
    tube(lip, 2.45, 10, 1);
  }
  double a = rear ? 2.768 : 3.16;
  P q;
  for (int s : {-1, 1}) {
    V t = c + R(a) * 348 + Y * (34 * s);
    rod(c + Y * (59 * s), t, 4.6);
    ball(t, 5);
  }
  for (int i = -5; i <= 5; i++) {
    double t = i * .27;
    q.push_back(c + R(a) * (338 + 32 * cos(t)) + Y * (35 * sin(t)));
  }
  tube(q, 4.6, 12, 2);
}
void frame() {
  rod(C - X * 46, S + U * 24, 17, 32);
  rod(C - X * 46, C, 20, 24);
  V mount = C - X * 78 + Y * 28;
  ax(mount, Y, -62, 16, 12);
  ax(mount, Y, 14, 21, 9, 6);
  rod(mount, mount + X * 45, 12);
  ball(C - X * 46, 20);
  rod(S, H, 16, 28);
  rod(C, H - D * 51, 18, 36);
  ax(H, D, -92, 45, 22, 32);
  for (double h : {-96., 49.}) {
    ax(H, D, h - 7, h + 7, 26, 32, 2);
    ax(H, D, h + 7, h + 12, 23);
  }
  ax(H, D, 60, 76, 21);
  ax(H, D, 76, 136, 15);
  ax(S, U, 14, 34.2, 23, 36, 2);
  ax(S, U, 34, 143, 15);
  V m = S + U * 24 - X * 19;
  ax(m, Y, -24, 24, 9);
  ax(m, Y, -28, -24, 7, 6);
  ax(m, Y, -31, -27, 5, 16);
  ax(C, Y, -40, 52, 26);
  V crown = H - D * 120;
  ax(H, D, -141, -102, 20);
  rod(crown - Y * 43, crown + Y * 43, 20, 24, 5);
  for (int s : {-1, 1}) {
    V y = Y * s;
    tube({crown + y * 41, crown + y * 47 + V{41, 0, -141}, B + y * 54 + V{-46, 0, 87}, B + y * 55},
         17, 22, 9, 10);
    tube({S + y * 9, V{255, 35. * s, 697}, A + y * 55}, 10, 16, 6, 8);
    tube({C + y * 24, V{347, 34. * s, 301}, A + y * 54}, 13, 18, 6, 10);
    for (V c : {A, B}) {
      ax(c, y, 49, 61, 19);
      if (!c.x)
        box(c + y * 55 + X * 15, X, Z, 25, 15, 5, 10);
    }
  }
  tube({C - X * 78 + Y * 28, V{343, 69, 251}, V{245, 72, 253}, V{58, 74, 270}}, 10);
  rod({48, 74, 271}, {76, 74, 269}, 13, 16, 2);
}
void bars() {
  V t = H + D * 132, g = t + V{44, 0, 48};
  tube({H + D * 100, t, t + V{9, 0, 17}, g}, 16, 24);
  ax(g, Y, -16, 16, 26, 32, 3);
  ax(g - Z * 17, X, 8, 24, 7, 6);
  ax(g - Z * 17, X, 23, 26, 4);
  for (int s : {-1, 1}) {
    V y = Y * s;
    V a = g + y * 387 - X * 36 + Z * 58, w = (y - X * .18 - Z * .07).unit();
    tube({g, g + y * 63, g + y * 125 - X * 14 + Z * 9, g + y * 233 - X * 27 + Z * 54, a - w * 60, a,
          a + w * 142},
         15, 22);
    ax(a, w, -15, 10, 22, 28, 2);
    ax(a, w, 11, 24, 19);
    ax(a, w, 25, 149, 19, 40, 3);
    ax(a, w, 148, 151, 17, 40, 1);
    ax(a, w, 21, 24, 19.5, 32, .6);
    V b = a + X * 26 - Z * 48;
    box((a + b) * .5, (b - a).unit(), Y, 39, 12, 11, 10, 2);
    ax(b, X, -14, 25, 12);
    V bolt = a + X * 11 - Z * 20;
    ax(bolt, Y, -14, 14, 7);
    ax(bolt, y, 14, 17, 4, 6);
    tube({b, b + y * 39 + X * 12 + Z * 1, b + y * 94 + X * 6 - Z * 9, b + y * 130 - X * 4 - Z * 22,
          b + y * 134 - X * 6 - Z * 31},
         8, 16, 7, 5);
    ball(b + y * 134 - X * 6 - Z * 31, 7);
  }
}
void saddle() {
  V o = S + U * 131 - X * 33;
  ax(o, U, -10, 15, 25);
  ax(o, Y, -23, 23, 13);
  box(o + X * 17, X, Y, 25, 27, 9, 5, 2);
  ax(o, Y, -34, 34, 8, 6);
  for (int s : {-1, 1}) {
    V c = o + Y * (35 * s) - X * 48;
    P spring;
    for (int i = 0; i <= 96; i++) {
      double a = T * i / 32;
      spring.push_back(c + X * (11 * cos(a)) + Y * (11 * sin(a)) + Z * (i * .27));
    }
    tube(spring, 3.1, 10, 1);
    ax(c, Z, -3, 1, 14);
    ax(c, Z, 25, 30, 14);
  }
  vector<L> l;
  P crossSections, heights;
  for (auto [x, w, h, z] : vector<array<double, 4>>{{-152, 8, 5, 68},
                                                    {-143, 52, 21, 68},
                                                    {-119, 85, 33, 66},
                                                    {-80, 99, 41, 60},
                                                    {-43, 94, 42, 55},
                                                    {-6, 78, 40, 54},
                                                    {40, 52, 30, 61},
                                                    {82, 39, 25, 64},
                                                    {137, 35, 24, 68},
                                                    {164, 28, 20, 66},
                                                    {176, 10, 9, 65},
                                                    {177, 4, 4, 65}}) {
    crossSections.push_back({x, w, h});
    heights.push_back({z});
  }
  crossSections = smooth(crossSections, 5);
  heights = smooth(heights, 5);
  for (int j = 0; j < crossSections.size(); j++) {
    auto [x, w, h] = crossSections[j];
    double z = heights[j].x;
    P p;
    for (int i = 0; i < 48; i++) {
      double a = T * i / 48;
      p.push_back(o + V{x, w * cos(a), z + h * sin(a)});
    }
    l.push_back(loop(p));
  }
  skin(l);
  for (int s : {-1, 1}) {
    V y = Y * s;
    tube({o + y * 68 - X * 119 + Z * 58, o + y * 49 - X * 73 + Z * 1, o + y * 23 - X * 32,
          o + y * 23 + X * 46, o + y * 20 + X * 103 + Z * 47},
         5);
    for (V d : P{{-102, 92, 68}, {-49, 96, 48}, {149, 32, 60}})
      ax(o + V{d.x, 0, d.z}, y, d.y - 5, d.y + 5, 8, 28, 3);
  }
}
void crank(V, V);
void drive() {
  for (int s : {-1, 1}) {
    V y = Y * s, d = V{.627, 0, -.779} * double(-s), o = C + y * (s == 1 ? 76 : 65),
      b = o + d * 191;
    ax(C, y, 38, 75, 15);
    ax(o, y, -10, 10, 21, 36, 4);
    ax(b, y, -9.4, 9.4, 15, 28, 3);
    crank(o, b);
    ax(b, y, -11, 112, 10, 24);
    ax(b, y, -14, -10, 8, 24);
    ax(o, y, 9, 15, 12, 24, 2);
    ax(o, y, 15, 18, 9, 24);
    V p = b + y * 59;
    ax(p, y, -42, 42, 12, 28, 2);
    for (int j : {-1, 1}) {
      for (int i : {-1, 1}) {
        box(p + X * (40 * i) + Z * (9 * j), X, Y, 6, 43, 3.2, 5);
        box(p + y * (41 * i) + Z * (9 * j), X, Y, 43, 6, 3.4, 5);
        V corner = p + X * (36 * i) + y * (37 * j);
        box(corner, X, Y, 10, 10, 12.65, 8, 1.5);
        ax(corner, Z, 11, 15, 4, 12);
        ax(corner, Z, 14, 16, 2, 6, .3);
        if (j == 1)
          ax(p + X * (40 * i), Z, 11, 15, 4, 12);
      }
      box(p + X * (40 * j), X, Y, 6, 4, 9, 3);
      box(p + y * (41 * j), X, Y, 9, 6, 9, 3);
    }
  }
}
// Tooth bands, five radial arms and chain plates
void cog(V o, double r, int teeth, double inner, double phase) {
  vector<L> l;
  for (auto [z, offset] :
       vector<pair<double, double>>{{-2, -1}, {-1, 0}, {1, 0}, {2, -1}, {2, 0}, {-2, 0}}) {
    P q;
    for (int i = 0; i < teeth; i++)
      for (auto [t, h] :
           vector<pair<double, double>>{{0, -4}, {.17, -3}, {.39, 3}, {.61, 3}, {.83, -3}})
        q.push_back(o + Y * z +
                    R(T * (i + t) / teeth + phase) * (l.size() < 4 ? r + h + offset : inner));
    l.push_back(loop(q));
  }
  reverse(l.begin(), l.end());
  skin(l, true);
  if (teeth > 20) {
    lathe(o, Y, {{-5, 79}, {-4, 78}, {4, 78}, {5, 79}, {5, 88}, {4, 89}, {-4, 89}, {-5, 88}}, 96,
          true);
    ax(o, Y, -9, 10, 28, 36, 3);
    for (int i = 0; i < 5; i++) {
      double a = pi / 2 + i * T / 5;
      V d = R(a), b = R(a + pi / 2);
      vector<L> arms;
      for (auto [x, w] : vector<pair<double, double>>{{15, 22},
                                                      {24, 16},
                                                      {32, 15},
                                                      {44, 12},
                                                      {57, 12},
                                                      {66, 15},
                                                      {72, 19},
                                                      {76, 24},
                                                      {81, 26}}) {
        P q;
        for (int j = 0; j < 16; j++) {
          double t = j * T / 16;
          q.push_back(o + d * x + b * (w * cos(t)) + Y * (7 * sin(t)));
        }
        arms.push_back(loop(q));
      }
      skin(arms);
      ax(o + d * 71, Y, -11, 6, 8);
      ax(o + d * 71, Y, -13, -10, 5.5, 16);
      ax(o + d * 71, Y, -14, -12, 3.5, 6);
    }
  } else
    ax(o, Y, -4, 5, 32, 36);
}
// The two tangent spans and the pitch-circle arcs form a closed chain path.
void transmission() {
  V a = A - Y * 47, b = C - Y * 47;
  double r = 38, h = 96;

  ax(A, Y, -52, -37, 23);
  ax(C, Y, -62, -46, 23);
  double alpha = atan2(b.z - a.z, b.x - a.x), beta = acos((r - h) / (b - a).len()),
         t = alpha + beta, u = alpha - beta;
  double d = ((b + R(t) * h) - (a + R(t) * r)).len(), arc = h * 2 * beta,
         total = 2 * d + arc + r * (T - 2 * beta);
  auto at = [&](double x) {
    if (x < d)
      return a + R(t) * r + R(t - pi / 2) * x;
    x -= d;
    if (x < arc)
      return b + R(t - x / h) * h;
    x -= arc;
    if (x < d)
      return b + R(u) * h + R(u - pi / 2) * x;
    return a + R(u - (x - d) / r) * r;
  };
  int n = 2 * round(total / 31.1);
  cog(a, r, 15, 27, t);
  cog(b, h, 39, 85, t + d * n / total * T / 39);
  for (int i = 0; i < n; i++) {
    V p = at(i * total / n), q = at((i + 1) * total / n), w = (q - p).unit(), k = w.cross(Y);
    ax(p, Y, -9, 9, 2.9, 14, .6);
    ax(p, Y, -9.5, -8.8, 1.65, 12, .2);
    ax(p, Y, -4, 4, 4.2, 10, 0);
    for (int s : {-1, 1}) {
      V y = Y * s;
      vector<L> l;
      for (double z : {i % 2 ? 5.6 : 3.9, i % 2 ? 7.3 : 5.5}) {
        P path;
        for (int j = 0; j <= 8; j++) {
          double g = T * j / 16;
          path.push_back(p + y * z + k * (5.7 * cos(g)) - w * (5.7 * sin(g)));
        }
        path.push_back((p + q) * .5 + y * z - k * 4.4);
        for (int j = 0; j <= 8; j++) {
          double g = T * j / 16;
          path.push_back(q + y * z - k * (5.7 * cos(g)) + w * (5.7 * sin(g)));
        }
        path.push_back((p + q) * .5 + y * z + k * 4.4);
        l.push_back(loop(path));
      }
      if (s > 0)
        reverse(l.begin(), l.end());
      linkL(l[0], l[1]);
      for (int j = 0; j < 2; j++) {
        L m = l[j];
        if (!j)
          reverse(m.begin(), m.end());
        int center = v((p + q) * .5 + Y * (s * (i % 2 ? 6.45 : 4.7) + (j ? -.83 : .83)));
        for (int k = 0; k < m.size(); k++)
          f(center, m[k], m[(k + 1) % m.size()]);
      }
    }
  }
}
V brake(bool rear) {
  V o = rear ? A : B, r = R(rear ? 1.037 : 1.785), w = R(rear ? -.511 : 3.388);
  V m = o + r * 374;
  ax(m, w, -15, 55, 8);
  ax(m, w, -16, 12, 14);
  ax(m, w, -21, -16, 9, 6);
  V bridge = m + w * 44;
  ax(bridge, Y, -34, 34, 9);
  for (int s : {-1, 1}) {
    V y = Y * s, p = o + r * 304 + y * 47;
    box(o + r * 304 + y * 24, w, r, 25, 8, 6, 5);
    ax(p, y, -22, 12, 7);
    ax(p, y, 4, 11, 11);
    ax(p, y, 11, 15, 7, 6);
    tube({p, p + y * 1 + r * 18 + w * 5, m + y * 42 - r * 32 + w * 9, m + y * 34 - r * 14 + w * 4,
          m + y * 17 - r * 3, m - y * 3},
         9, 16, 6);
    ax(p, w, -10, 12, 12);
    ax(p, w, -15, -9, 8, 6);
    ax(p, w, -17, -14, 5, 16);
    ax(p, y, 14.2, 17.8, 5.2, 18);
    V pivot = m + y * 40 - r * 24;
    ax(pivot, w, -12, 11, 7);
    ax(pivot, w, -15, -12, 5);
  }
  V q = m - Y * 37 - r * 21;
  rod(q, q + r * 46, 6);
  ax(q, r, 24, 31, 8, 18);
  ax(q, r, 32, 44, 10, 8);
  ax(q, r, 44, 54, 7);
  return q + r * 54;
}
// Each lever shares the clamp coordinates used in bars().
void cables() {
  V dir = (H - S).unit(), p = S + dir * 121 - Y * 19, q = H - dir * 208 - Y * 19;
  for (V v : {p, q}) {
    ax(v + Y * 19, dir, -7, 7, 18);
    ax(v, dir, -8, 8, 5);
  }
  V g = H + D * 132 + V{44, 0, 48};
  for (int s : {-1, 1}) {
    V y = Y * s, a = g + y * 387 - X * 36 + Z * 58, b = a + X * 26 - Z * 48 + X * 25;
    ax(b, X, -2, 9, 8);
    ax(b, X, 8, 15, 6);
    V end = brake(s < 0);
    if (s < 0)
      tube({b + X * 12, b + X * 43 + Y * 20 - Z * 1, b + X * 51 + Y * 74 - Z * 35,
            b + X * 26 + Y * 145 - Z * 103, b - X * 63 + Y * 226 - Z * 165, q + X * 44 - Z * 4, q,
            q - dir * 80, p + dir * 80, p, S - Z * 5 - Y * 20, end + V{44, 0, 39},
            end + V{16, 0, 22}, end},
           3.6, 12, 10);
    else
      tube({b + X * 12, b - X * 52 - Y * 107 - Z * 29, b - X * 28 - Y * 231 - Z * 95,
            end + V{-32, 88, 92}, end + V{-11, 19, 35}, end},
           3.6, 12, 10);
  }
}
int main() {
  wheel(A, true);
  wheel(B, false);
  frame();
  bars();
  saddle();
  drive();
  transmission();
  cables();
}
void crank(V o, V b) {
  V u = (b - o).unit(), w = u.cross(Y);
  vector<L> l;
  for (auto [x, r, h] : vector<array<double, 3>>{{0, 19, 9},
                                                 {10, 18, 10},
                                                 {24, 16, 10},
                                                 {43, 15, 10},
                                                 {120, 14.7, 9.8},
                                                 {166, 14, 9},
                                                 {183, 14, 9},
                                                 {191, 13, 8}}) {
    P p;
    for (int j = 0; j < 32; j++) {
      double a = T * j / 32;
      auto corner = [](double x) { return copysign(pow(abs(x), .7), x); };
      p.push_back(o + u * x + Y * (h * corner(cos(a))) + w * (r * corner(sin(a))));
    }
    l.push_back(loop(p));
  }
  skin(l);
}
