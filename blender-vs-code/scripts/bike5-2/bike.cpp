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
  V operator*(double k) const { return {x * k, y * k, z * k}; }
  double dot(V b) const { return x * b.x + y * b.y + z * b.z; }
  V cross(V b) const { return {y * b.z - z * b.y, z * b.x - x * b.z, x * b.y - y * b.x}; }
  double len() const { return sqrt(dot(*this)); }
  V u() const { return *this * (1 / len()); }
};
V X{1}, Y{0, 1}, Z{0, 0, 1};
V polar(double a) { return X * cos(a) + Z * sin(a); }
using Path = vector<V>;
Path pts;
vector<array<int, 3>> faces;
int point(V p) {
  pts.push_back(p);
  return pts.size();
}
void tri(int a, int b, int c) { faces.push_back({a, b, c}); }
void quad(int a, int b, int c, int d) {
  tri(a, b, c);
  tri(a, c, d);
}
void join(int a, int b, int n) {
  for (int i = 0; i < n; i++) {
    int j = (i + 1) % n;
    quad(a + i, a + j, b + j, b + i);
  }
}
void cap(int a, int n, bool rev) {
  for (int i = 1; i < n - 1; i++)
    tri(a, a + i + rev, a + i + !rev);
}
V perp(V d) { return d.cross(abs(d.y) < .9 ? Y : Z).u(); }
using Profile = vector<pair<double, double>>;
// Profiles are pairs of axial position and radius, in millimeters.
void lathe(V o, V d, Profile p, int n = 32, bool loop = false, double off = 0) {
  d = d.u();
  V a = perp(d), b = d.cross(a);
  int start = pts.size() + 1, k = start;
  for (auto [h, r] : p) {
    for (int i = 0; i < n; i++) {
      double t = T * i / n + off;
      point(o + d * h + (a * cos(t) + b * sin(t)) * r);
    }
    if (k > start)
      join(k - n, k, n);
    k += n;
  }
  if (loop)
    join(k - n, start, n);
  else {
    cap(start, n, 1);
    cap(k - n, n, 0);
  }
}
void rod(V a, V b, double r, int n = 24, double bevel = 0) {
  double l = (b - a).len(), e = min({bevel, l * .45, r * .8});
  if (e)
    lathe(a, b - a,
          {{0, r - e}, {e * .3, r - e * .3}, {e, r}, {l - e, r}, {l - e * .3, r - e * .3}, {l, r - e}},
          n);
  else
    lathe(a, b - a, {{0, r}, {l, r}}, n);
}
void ball(V o, double r, int n = 16, V scale = {1, 1, 1}) {
  int s = pts.size() + 1;
  for (int i = 1; i < n / 2; i++) {
    double a = pi * i / (n / 2) - pi / 2;
    for (int j = 0; j < n; j++)
      point(o + V{scale.x * r * cos(a) * cos(T * j / n), scale.y * r * cos(a) * sin(T * j / n),
                  scale.z * r * sin(a)});
    if (i > 1)
      join(s + (i - 2) * n, s + (i - 1) * n, n);
  }
  cap(s, n, 1);
  cap(pts.size() - n + 1, n, 0);
}
Path spline(Path p, int m = 6) {
  Path q;
  for (int i = 0; i + 1 < p.size(); i++) {
    V a = p[i], b = p[i + 1], v = (b - p[max(0, i - 1)]) * .5,
      w = (p[min(i + 2, (int)p.size() - 1)] - a) * .5;
    for (int j = 0; j < m; j++) {
      double t = double(j) / m, u = 1 - t;
      q.push_back(a * (u * u * (1 + 2 * t)) + b * (t * t * (1 + 2 * u)) + v * (t * u * u) -
                  w * (u * t * t));
    }
  }
  q.push_back(p.back());
  return q;
}
// Transport the cross section along the centerline without sudden twists.
void tube(Path p, double r, int n = 16, double end = 0) {
  int s = pts.size() + 1;
  V a = perp((p[1] - p[0]).u());
  for (int i = 0; i < p.size(); i++) {
    V d = (p[min(i + 1, (int)p.size() - 1)] - p[max(i - 1, 0)]).u();
    a = (a - d * a.dot(d)).u();
    V b = d.cross(a);
    for (int j = 0; j < n; j++)
      point(p[i] + (a * cos(T * j / n) + b * sin(T * j / n)) *
                       (r + ((end ? end : r) - r) * i / (p.size() - 1)));
    if (i)
      join(s + (i - 1) * n, s + i * n, n);
  }
  cap(s, n, 1);
  cap(pts.size() - n + 1, n, 0);
}
void bend(Path p, double r, int n = 16, double end = 0) { tube(spline(p), r, n, end); }
// Rear axle, front axle, bottom bracket, seat cluster and head tube.
V R{0, 0, 350}, F{1218, 0, 350}, B{579, 0, 291}, S{359, 0, 771}, H{1068, 0, 787};
V seat = (S - B).u(), head = V{-.236, 0, 1}.u();
void wheel(V o) {
  Profile tire;
  for (int i = 0; i < 36; i++) {
    double a = T * i / 36;
    tire.push_back({21 * cos(a), 329 - 21 * sin(a)});
  }
  lathe(o, Y, tire, 160, true);
  lathe(o, Y,
        {{-14, 314},
         {14, 314},
         {15, 313},
         {15, 309},
         {14, 308},
         {14, 297},
         {11, 294},
         {8, 293},
         {-8, 293},
         {-11, 294},
         {-14, 297},
         {-14, 308},
         {-15, 309},
         {-15, 313}},
        160, true);
  rod(o - Y * 50, o + Y * 50, 16, 36, 2);
  for (int s : {-1, 1}) {
    V y = Y * s;
    lathe(o, y,
          {{18, 16}, {24, 19}, {26, 30}, {27, 31}, {31, 31}, {32, 30}, {32, 20}, {37, 17}, {47, 17}},
          40);
    rod(o + y * 34, o + y * 39, 18, 32, 1);
    rod(o + y * 40, o + y * 44, 17.5, 32, .6);
    rod(o + y * 44, o + y * 70, 7);
    for (int i = 0; i < 18; i++) {
      double a = T * (i * 2 + (s == 1)) / 36 + .025, b = a + (i % 2 ? 1 : -1) * T * 6 / 36;
      V q = o + polar(a) * 295 + y * 2, h = o + polar(b) * 26 + y * 32;
      rod(q + (h - q).u() * 3, q, 3.1, 14, .45);
      rod(h, q, 1.14, 10);
      rod(q + (h - q).u() * 11, q, 2.25, 10);
      ball(h, 2.5, 10);
    }
  }
}
void frame() {
  rod(B, S + seat * 26, 17.5, 40);
  rod(S, H, 15.5, 40);
  rod(B, H - head * 57, 18, 40);
  rod(H - head * 83, H + head * 44, 21, 40);
  rod(B - Y * 40, B + Y * 40, 24, 40, 2);
  for (int s : {1, -1}) {
    V y = Y * s;
    bend({R + y * 53, R + (S - R) * .52 + y * 40, R + (S - R) * .69 + y * 38, S + y * 9 - seat * 5}, 10);
    bend({R + y * 53, B - X * 160 + y * 36 + Z * 10, B - X * 92 + y * 33 + Z * 6, B + y * 27}, 11);
    V a = H - head * 90;
    bend({a + y * 12, a + y * 32 + X * 3 - Z * 3, a + y * 46 + X * 16 - Z * 45,
          F + y * 49 + V{-54, 0, 122}, F + y * 49 + V{-23, 0, 50}, F + y * 49},
         17, 28, 9);
  }
  rod(S, S + seat * 136, 14.8, 32);
  rod(H, H + head * 124, 15, 32);
}
void bolt(V p, V d, double r = 8) {
  rod(p - d * 2, p + d * 2, r * 1.23, 24, .7);
  rod(p + d * 2, p + d * 7, r, 6, .6);
  rod(p + d * 6, p + d * 8, r * .57, 16, .5);
}
void fittings() {
  for (V o : {R, F})
    for (int s : {-1, 1}) {
      V y = Y * s;
      rod(o + y * 47, o + y * 59, 18, 32, 3);
      rod(o + y * 55, o + y * 58, 15, 32, 1);
      rod(o + y * 58, o + y * 62, 13, 32, .7);
      rod(o + y * 61, o + y * 68, 11, 6, 1);
      rod(o + y * 67, o + y * 73, 7.4, 24, 2);
    }
  lathe(H, head,
        {{-99, 16},
         {-96, 21},
         {-93, 22},
         {-92, 20},
         {-91, 23},
         {-89, 23},
         {-88, 25},
         {-82, 25},
         {-80, 21}},
        40);
  lathe(H, head,
        {{40, 21},
         {42, 24},
         {45, 24},
         {46, 25},
         {53, 25},
         {55, 19},
         {59, 19},
         {60, 20},
         {66, 20},
         {68, 16}},
        40);
  rod(S + seat * 15, S + seat * 33, 22, 40, 2);
  V c = S + seat * 24 - X * 21;
  rod(c - Y * 13, c + Y * 13, 8, 24, 1);
  bolt(c - Y * 13, Y * (-1), 5);
  for (double f : {.165, .73}) {
    V q = S + (H - S) * f, d = (H - S).u();
    rod(q - d * 7, q + d * 7, 17.2, 36, 1);
    rod(q - d * 6 - Y * 16 - Z * 4, q + d * 6 - Y * 16 - Z * 4, 5, 16, 1);
  }
}
void guard(V o, bool front) {
  double start = (front ? 73 : -14) * pi / 180, stop = (front ? 193 : 177) * pi / 180;
  Profile p = {{-29, 353}, {-28, 361}, {-22, 365}, {-14, 368},  {-6, 369.6}, {0, 370},
               {6, 369.6}, {14, 368},  {22, 365},  {28, 361},   {29, 353},   {28, 351},
               {26, 352},  {23, 359},  {18, 362},  {10, 364.5}, {0, 365.5},  {-10, 364.5},
               {-18, 362}, {-23, 359}, {-26, 352}, {-28, 351}};
  int n = p.size(), k = pts.size() + 1;
  for (int i = 0; i <= 96; i++) {
    for (auto [w, r] : p) {
      double a = start + (stop - start) * i / 96 +
                 .030 * pow(w / 29, 2) *
                     (i == 0    ? 1
                      : i == 96 ? -1
                                : 0);
      point(o + polar(a) * r + Y * w);
    }
    if (i)
      join(k + (i - 1) * n, k + i * n, n);
  }
  // close arched strip
  for (int j : {0, 96}) {
    int a = k + j * n;
    for (int i = 0; i < 10; i++) {
      int l = a + i, u = a + n - 1 - i;
      if (j)
        quad(l, l + 1, u - 1, u);
      else
        quad(l, u, u - 1, l + 1);
    }
  }
  V d = polar((front ? 181 : 158) * pi / 180);
  Path brace;
  for (int s : {-1, 1}) {
    V y = Y * s;
    rod(o + y * 54 - Z * 6, o + d * 354 + y * 30, 4, 16);
    rod(o + y * 54 - Z * 6, o + d * 32 + y * 52 - Z * 5, 5, 16, 1);
  }
  for (int i = 0; i <= 16; i++) {
    double a = pi * i / 16;
    brace.push_back(o + d * (354 + 18 * sin(a)) - Y * (30 * cos(a)));
  }
  tube(brace, 4);
}
V bar = H + Z * 174 + X * 24;
void steering() {
  bend({H + head * 105, H + head * 128, H + V{-28, 0, 139}, bar - X * 12, bar}, 15.8, 32);
  rod(bar - Y * 15, bar + Y * 15, 23, 40, 3);
  bolt(bar + X * 12 - Z * 16, X, 5);
  for (int s : {-1, 1}) {
    V y = Y * s;
    V a = bar + y * 289 - X * 43 + Z * 57, d = (y - X * .234 - Z * .064).u();
    bend({bar, bar + y * 100, bar + y * 145 - X * 15 + Z * 9, bar + y * 232 - X * 30 + Z * 49, a,
          a + d * 42},
         14, 28);
    lathe(a, d,
          {{20, 15},
           {24, 18},
           {31, 18},
           {33, 17},
           {34, 18},
           {144, 18.8},
           {146, 18},
           {147, 19},
           {151, 18},
           {154, 14},
           {155, 6}},
          36);
    rod(a - d * 7, a + d * 18, 18, 28, 2);
    rod(a + d * 17, a + d * 21, 16, 32, .7);
    rod(a + d * 30, a + d * 32, 18.6, 32, .5);
    V q = a + X * 22 - Z * 53;
    bend({a - Z * 7, a + X * 8 - Z * 33, q, q + X * 13}, 12, 20);
    bolt(q - y * 10, y * (-1), 6);
    bolt(a + X * 10 - Z * 21 - y * 10, y * (-1), 5);
    bend({q, q + y * 42 - X * 2 + Z * 4, q + y * 94 - X * 15 - Z * 4, q + y * 135 - X * 19 - Z * 16,
          q + y * 140 - X * 20 - Z * 22},
         8, 20, 5.5);
    ball(q + y * 140 - X * 20 - Z * 22, 7);
  }
}
void saddle() {
  V c = S + seat * 125;
  rod(c - seat * 14, c + seat * 7, 24, 32, 3);
  rod(c - Y * 29, c + Y * 29, 12, 24, 2);
  rod(c - Y * 18 + Z * 4, c + Y * 18 + Z * 4, 13, 24, 2);
  for (int s : {-1, 1}) {
    V y = Y * s;
    bend({c - X * 139 + y * 58 + Z * 67, c - X * 80 + y * 32 + Z * 13, c - X * 52 + y * 25 + Z * 9,
          c + X * 36 + y * 25 + Z * 12, c + X * 87 + y * 18 + Z * 40, c + X * 115 + y * 12 + Z * 62},
         4.7);
    bolt(c + y * 29, y, 6);
  }
  Path sections = spline({{-169, 4, 6},
                          {-161, 48, 20},
                          {-136, 84, 30},
                          {-99, 94, 33},
                          {-53, 83, 34},
                          {0, 55, 33},
                          {55, 38, 28},
                          {120, 34, 24},
                          {144, 28, 20},
                          {155, 14, 14},
                          {158, 2, 5}},
                         5);
  int n = 48, k = pts.size() + 1;
  for (auto [x, w, r] : sections) {
    for (int i = 0; i < n; i++) {
      double a = T * i / n;
      double z = 74 + max(0., x) * .026 + 7 * exp(-pow((x + 122) / 48, 2));
      point(c + V{x, w * cos(a), z + r * sin(a) - max(0., -sin(a)) * 21 * exp(-pow((x + 54) / 60, 2))});
    }
    if (k != pts.size() + 1 - n)
      join(pts.size() + 1 - 2 * n, pts.size() + 1 - n, n);
  }
  cap(k, n, 1);
  cap(pts.size() + 1 - n, n, 0);
  for (int s : {1, -1})
    for (auto [x, w, z] : Path{{-134, 84, 80}, {-78, 91, 65}, {117, 34, 75}})
      ball(c + V{x, w * s, z}, 8, 20, {1, .63, 1});
}
// Variable width rounded rectangle sections along a straight axis
void blade(V o, V d, V normal, Path sections, double bevel) {
  V side = normal.cross(d);
  int n = 20, k = pts.size() + 1;
  for (auto [x, w, h] : sections) {
    double r = min({w * .95, h * .95, bevel});
    for (int j = 0; j < n; j++) {
      int c = j / 5;
      double a = (c + (j % 5) / 4.) * pi / 2;
      point(o + d * x + side * ((c == 0 || c == 3 ? w - r : r - w) + r * cos(a)) +
            normal * ((c < 2 ? h - r : r - h) + r * sin(a)));
    }
    if (k != pts.size() + 1 - n)
      join(pts.size() + 1 - 2 * n, pts.size() + 1 - n, n);
  }
  cap(k, n, 1);
  cap(pts.size() + 1 - n, n, 0);
}
void sprocket(V o, int count, double r, double phase) {
  int n = count * 10, k = pts.size() + 1;
  for (auto [h, dr] : Profile{{-2.4, -15}, {-2.4, -5}, {-1.6, 0}, {1.6, 0}, {2.4, -5}, {2.4, -15}}) {
    for (int i = 0; i < n; i++) {
      double tooth[] = {-4, -3.6, -2, .9, 4, 4.5, 4, .9, -2, -3.6};
      point(o + Y * h + polar(phase + T * i / n) * (r + (dr == 0 ? tooth[i % 10] : dr)));
    }
    // polar tangent cross +Y points inward
    int a = pts.size() + 1 - n;
    if (a != k)
      join(a, a - n, n);
  }
  join(k, k + 5 * n, n);
}
void drive() {
  V a = R - Y * 43, b = B - Y * 65;
  // Solve for the pitch using two external tangents and two contact arcs.
  double D = (B - R).len(), alpha = atan2(B.z - R.z, B.x), p = 14, r, t, theta, l;
  int N = 110;
  for (int i = 0; i < 24; i++) {
    r = 44 * p / T;
    t = 17 * p / T;
    theta = asin((r - t) / D);
    l = D * cos(theta);
    p = (2 * l + (pi + 2 * theta) * r + (pi - 2 * theta) * t) / N;
  }
  double top = alpha + pi / 2 + theta, bot = alpha - pi / 2 - theta;
  auto chain = [&](double x) {
    if (x < l)
      return (a + polar(top) * t) * (1 - x / l) + (b + polar(top) * r) * (x / l);
    x -= l;
    if (x < (pi + 2 * theta) * r)
      return b + polar(top - x / r) * r;
    x -= (pi + 2 * theta) * r;
    if (x < l)
      return (b + polar(bot) * r) * (1 - x / l) + (a + polar(bot) * t) * (x / l);
    return a + polar(bot - (x - l) / t) * t;
  };
  sprocket(a, 17, t, top);
  sprocket(b, 44, r, top + fmod(l, p) / r);
  rod(a - Y * 3, a + Y * 4, t - 9, 44, 1);
  lathe(b, Y,
        {{-5, r - 21},
         {-5, r - 10},
         {-3, r - 8},
         {3, r - 8},
         {5, r - 10},
         {5, r - 21},
         {4, r - 22},
         {-4, r - 22}},
        120, true);
  rod(B - Y * 74, B + Y * 70, 16, 36, 1);
  rod(b - Y * 6, b + Y * 6, 26, 40, 2);
  for (int j = 0; j < 5; j++) {
    V d = polar(pi / 2 + j * T / 5);
    blade(b, d, Y,
          spline({{10, 21, 6},
                  {25, 16, 6},
                  {46, 10, 5},
                  {64, 11, 5},
                  {75, 17, 5},
                  {80, 25, 4.9},
                  {86, 27, 4}},
                 4),
          3);
    V q = b + d * 71;
    rod(q - Y * 9, q - Y * 10.5, 2.7, 6);
    rod(q + Y * 4, q - Y * 7, 7, 24, 1);
    rod(q - Y * 7, q - Y * 10, 4.8, 16, 1);
  }
  for (int i = 0; i < N; i++) {
    V h = chain(i * p), g = chain((i + 1) * p), d = (g - h).u(), y = (Y - d * d.y).u();
    rod(h - Y * 4, h + Y * 4, 4, 14);
    rod(h - Y * 7.65, h + Y * 7.65, 2.8, 16, .55);
    for (int s : {-1, 1}) {
      V q = h + y * ((i % 2 ? 5.6 : 3.9) * s);
      blade(q, d, y,
            {{-5.7, 1, .5},
             {-5, 3, .8},
             {-3, 5, .8},
             {0, 5.8, .8},
             {3, 5, .8},
             {p / 2, 4, .8},
             {p - 3, 5, .8},
             {p, 5.8, .8},
             {p + 3, 5, .8},
             {p + 5, 3, .8},
             {p + 5.7, 1, .5}},
            .48);
    }
  }
}
void pedals() {
  for (int s : {-1, 1}) {
    V y = Y * s, d = V{-120., 0, 144.}.u() * s, o = B + y * (s < 0 ? 78 : 67), c = o + d * 179;
    blade(o, d, y,
          {{-20, 3, 5},
           {-17, 12, 8},
           {-10, 18, 9},
           {0, 21, 10},
           {14, 18, 10},
           {35, 14, 9},
           {151, 14, 9},
           {173, 16, 10},
           {182, 14, 9},
           {188, 8, 7},
           {189, 3, 5}},
          4.5);
    rod(o + y * 9, o + y * 13, 11, 32, 1.5);
    rod(o + y * 13, o + y * 15, 9, 28, 1);
    rod(o + y * 14, o + y * 16, 7.8, 28, .5);
    rod(c - y * 11, c + y * 113, 8.4, 24, 1);
    rod(c + y * 14, c + y * 106, 11, 24, 1);
    V center = c + y * 59;
    for (int z : {-1, 1}) {
      int k = pts.size() + 1, n = 36;
      for (auto [h, r] :
           Profile{{-3, 3}, {-3, 11}, {-2, 12}, {2, 12}, {3, 11}, {3, 3}, {2, 2}, {-2, 2}}) {
        for (int j = 0; j < n; j++) {
          int l = j / 9;
          double a = (l + (j % 9) / 8.) * pi / 2;
          point(center + V{(l == 0 || l == 3 ? 35. : -35.) + r * cos(a),
                           (l < 2 ? 37. : -37.) + r * sin(a), z * 10 + h});
        }
        int u = pts.size() + 1 - n;
        if (u != k)
          join(u - n, u, n);
      }
      join(k + 7 * n, k, n);
      for (int i : {-1, 1})
        for (int j : {-1, 1}) {
          V q = center + X * (i * 36) + Y * (j * 39);
          if (z == 1) {
            blade(q - Z * 10, Z, Y, {{0, 10, 9}, {20, 10, 9}}, 4);
          }
          for (V v : {q, center + X * (i * 42) + Y * (j * 16), center + X * (i * 17) + Y * (j * 44)})
            rod(v + Z * (12 * z), v + Z * (15 * z), 3.2, 8, .6);
        }
    }
  }
}
// Local radial and circumferential axes keep both pads aligned with the rim.
V brake(bool front) {
  V o = front ? F : R, d = polar((front ? 99 : 57) * pi / 180), f = Y.cross(d), pivot = o + d * 382;
  V mount = front ? H - head * 89 : R + (S - R) * .709;
  rod(mount - Y * 39, mount + Y * 39, 10, 24, 2);
  rod(mount, pivot, 8, 24);
  rod(pivot - f * 16, pivot + f * 16, 12, 24, 2);
  bolt(pivot + f * (front ? 16 : -16), f * (front ? 1 : -1), 6);
  for (int s : {-1, 1}) {
    V y = Y * s;
    V pad = o + d * 300 + y * 20;
    blade(pad, f, y, {{-25, 5, 5}, {-21, 9, 7}, {21, 9, 7}, {25, 6, 6}}, 3);
    rod(pad, pad + y * 34, 7, 20);
    V j = pad + y * 23 + d * (front ? -5 : 9);
    rod(j - y * 6, j + y * 6, 15, 28, 2);
    bolt(j + y * 6, y, 7);
    Path arm = spline({j, j + d * 20 - y * 2, j + d * 48 + y * 1 - f * 5, j + d * 69 - y * 7 - f * 6,
                       pivot + y * 19 - f * 5, pivot});
    // flat arms curving over the tire
    int n = 16, k = pts.size() + 1;
    for (int i = 0; i < arm.size(); i++) {
      V v = (arm[min((int)arm.size() - 1, i + 1)] - arm[max(0, i - 1)]).u(), w = v.cross(f).u(),
        u = w.cross(v);
      for (int j = 0; j < n; j++) {
        double a = T * j / n;
        auto rounded = [](double x) { return copysign(pow(abs(x), .48), x); };
        point(arm[i] + u * (10 * rounded(cos(a))) + w * (6 * rounded(sin(a))));
      }
      if (i)
        join(k + (i - 1) * n, k + i * n, n);
    }
    cap(k, n, 1);
    cap(pts.size() + 1 - n, n, 0);
    V h = j + d * 61 - f * 6 - y * 3;
    rod(h - y * 7, h + y * 7, 9, 20, 1);
    bolt(h + y * 7, y, 4);
  }
  V q = pivot - Y * 32 - d * (front ? 21 : 8);
  lathe(q, d, {{-4, 6}, {18, 6}, {19, 10}, {28, 10}, {29, 7}, {36, 7}, {37, 5}}, 20);
  rod(q, q + Y * 23 + d * (front ? 17 : 6), 6);
  return q + d * 36;
}
void cables() {
  V rear = brake(false), front = brake(true);
  V m = S + (H - S) * .165 - Y * 17 - Z * 4, n = S + (H - S) * .73 - Y * 17 - Z * 4;
  rod(m, n, 2.9, 16);
  bend({rear, rear + V{39, 0, 45}, S - X * 43 - Y * 26 - Z * 14, S + X * 6 - Y * 24 - Z * 5, m}, 3.4);
  for (int s : {-1, 1}) {
    V q = bar + Y * (s * 289) - X * 21 + Z * 4, u = Y * (-s);
    rod(q, q + u * 27, 7, 20, 1);
    rod(q + u * 24, q + u * 34, 5, 16, 1);
    if (s < 0)
      bend({q + u * 32, q + u * 66 + X * 16 - Z * 7, H + V{14, -139, 128}, H + V{7, -95, 72},
            H + V{-61, -52, 19}, n},
           3.5);
    else {
      Path wire;
      V a = q + u * 32, b = a + u * 105 - X * 19, c = front + Z * 136 - X * 34 + Y * 74;
      for (int i = 0; i <= 40; ++i) {
        double t = i / 40., v = 1 - t;
        wire.push_back(a * (v * v * v) + b * (3 * v * v * t) + c * (3 * v * t * t) +
                       front * (t * t * t));
      }
      tube(wire, 3.4);
    }
  }
}
void details() {
  V c = S + seat * 125;
  for (int s : {-1, 1}) {
    V q = c - X * 73 + Y * (s * 29) + Z * 11;
    Path coil;
    for (int i = 0; i <= 128; i++) {
      double a = i * T / 32;
      coil.push_back(q + V{12 * cos(a), 12 * sin(a), i * .24});
    }
    tube(coil, 2.7, 10);
    rod(q - Z * 2, q + Z * 3, 17, 24, 1);
    rod(q + Z * 30, q + Z * 34, 17, 24, 1);
  }
  V a = B + V{-173, 0, 6}, p = a + V{-3, 49, -42}, e = R + V{64, 67, -85};
  rod(a - Y * 34, a + Y * 49, 12, 20, 1);
  rod(a + Y * 42, p, 12, 20);
  rod(p - Y * 11, p + Y * 11, 14, 24, 1);
  bolt(p + Y * 11, Y, 7);
  rod(p, e, 8.7, 24);
  V d = (e - p).u();
  rod(p, p + d * 54, 11, 24, 2);
  rod(e - d * 22, e + d * 6, 11, 20, 3);
  rod(p + d * 30 + Z * 6, p + d * 99 + Z * 6, 5, 16);
}
int main() {
  wheel(F);
  wheel(R);
  frame();
  fittings();
  guard(R, 0);
  guard(F, 1);
  steering();
  saddle();
  drive();
  pedals();
  cables();
  details();
  for (auto p : pts)
    printf("v %.4f %.4f %.4f\n", p.x, p.y, p.z);
  for (auto [a, b, c] : faces)
    printf("f %d %d %d\n", a, b, c);
}
