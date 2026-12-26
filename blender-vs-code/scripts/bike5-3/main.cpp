#include <algorithm>
#include <cmath>
#include <cstdio>
#include <numbers>
#include <utility>
#include <vector>
using namespace std;
constexpr double pi = numbers::pi, D = pi / 180;
struct V {
  double x = 0, y = 0, z = 0;
  V operator+(V b) const { return {x + b.x, y + b.y, z + b.z}; }
  V operator-(V b) const { return {x - b.x, y - b.y, z - b.z}; }
  V operator*(double s) const { return {x * s, y * s, z * s}; }
  V cross(V b) const {
    return {y * b.z - z * b.y, z * b.x - x * b.z, x * b.y - y * b.x};
  }
  double dot(V b) const { return x * b.x + y * b.y + z * b.z; }
  double len() const { return sqrt(dot(*this)); }
  V unit() const { return *this * (1 / len()); }
};
V X{1}, Y{0, 1}, Z{0, 0, 1};
V rad(double t) { return X * cos(t) + Z * sin(t); }
using Path = vector<V>;
using Ring = vector<int>;
int nv = 0;
int vertex(V a) {
  printf("v %.5f %.5f %.5f\n", a.x, a.y, a.z);
  return ++nv;
}
void face(int a, int b, int c, int d = 0) {
  if (d)
    printf("f %d %d %d %d\n", a, b, c, d);
  else
    printf("f %d %d %d\n", a, b, c);
}
void join(const Ring &a, const Ring &b, bool reverse = false) {
  for (int i = 0, n = a.size(); i < n; i++) {
    int j = (i + 1) % n;
    if (reverse)
      face(a[i], b[i], b[j], a[j]);
    else
      face(a[i], a[j], b[j], b[i]);
  }
}
void cap(Ring r, bool flip) {
  if (flip)
    reverse(r.begin(), r.end());
  for (int i = 2; i < r.size(); i++)
    face(r[0], r[i - 1], r[i]);
}
template <class F> Ring ring(int n, F f) {
  Ring r;
  for (int j = 0; j < n; j++)
    r.push_back(vertex(f(j * 2 * pi / n)));
  return r;
}
using Profile = vector<pair<double, double>>;
void turn(V p, V axis, Profile pr, int n = 24, bool closed = false) {
  V w = axis.unit(), u = w.cross(abs(w.z) < .8 ? Z : X).unit(), v = w.cross(u);
  Ring first, last;
  for (auto [h, r] : pr) {
    auto a = ring(
        n, [&](double t) { return p + w * h + (u * cos(t) + v * sin(t)) * r; });
    if (last.empty())
      first = a;
    else
      join(last, a);
    last = a;
  }
  if (closed)
    join(last, first);
  else
    cap(first, true), cap(last, false);
}
void rod(V a, V b, double r, int n = 16, double bevel = 0) {
  double l = (b - a).len(), e = min({bevel, l * .45, r * .8});
  Profile p = {{0, r}, {l, r}};
  if (e)
    p = {{0, r - e}, {e * .3, r - .3 * e},     {e, r},
         {l - e, r}, {l - .3 * e, r - .3 * e}, {l, r - e}};
  turn(a, b - a, p, n);
}
void ball(V p, double r, int n = 16, V axis = Z, double scale = 1) {
  Profile pr;
  for (int i = 1; i < n / 2; i++) {
    double t = 2 * pi * i / n;
    pr.emplace_back(-r * cos(t) * scale, r * sin(t));
  }
  turn(p, axis, pr, n);
}
Path smooth(Path p, int steps = 5) {
  Path q;
  int n = p.size();
  for (int i = 1; i < n; i++) {
    V a = p[i - 1], b = p[i], m = (b - p[max(0, i - 2)]) * .5,
      k = (p[min(i + 1, n - 1)] - a) * .5;
    for (int j = 0; j < steps; j++) {
      double t = double(j) / steps;
      q.push_back(a + (b - a) * (t * t * (3 - 2 * t)) +
                  m * (t * (1 - t) * (1 - t)) - k * (t * t * (1 - t)));
    }
  }
  q.push_back(p.back());
  return q;
}
void tube(Path p, double r, int n = 14, int steps = 5, double endr = 0) {
  if (steps)
    p = smooth(p, steps);
  Ring last;
  V u;
  for (int i = 0, m = p.size(); i < m; i++) {
    V w = (p[min(i + 1, m - 1)] - p[max(i - 1, 0)]).unit();
    if (!i)
      u = w.cross(abs(w.z) < .8 ? Z : X).unit();
    V v = w.cross(u).unit();
    u = v.cross(w);
    double R = r + (endr ? endr - r : 0) * i / (m - 1);
    auto a =
        ring(n, [&](double t) { return p[i] + (u * cos(t) + v * sin(t)) * R; });
    if (i)
      join(last, a);
    else
      cap(a, true);
    last = a;
  }
  cap(last, false);
}
V rear{0, 0, 350}, front{1226, 0, 350}, bb{555, 0, 277}, seat{335, 0, 760},
    head{1042, 0, 779};
V S = (seat - bb).unit(), H = V{-.25, 0, 1}.unit();
void wheel(V c, bool back) {
  Profile tire;
  for (int j = 0; j < 28; j++) {
    double t = j * 2 * pi / 28;
    tire.emplace_back(22 * sin(t), 332 + 18 * cos(t));
  }
  turn(c, Y, tire, 160, true);
  turn(c, Y,
       {{-13, 316},
        {-13, 319},
        {-11, 320},
        {11, 320},
        {13, 319},
        {13, 304},
        {10, 304},
        {5, 303},
        {-5, 303},
        {-10, 304},
        {-13, 304}},
       144, true);
  turn(c, Y,
       {{-49, 12},
        {-42, 16},
        {-34, 17},
        {-32, 32},
        {-28, 32},
        {-26, 20},
        {-21, 16},
        {-14, 14},
        {14, 14},
        {21, 16},
        {26, 20},
        {28, 32},
        {32, 32},
        {34, 17},
        {42, 16},
        {49, 12}},
       40);
  rod(c - Y * 78.4, c + Y * 78.4, 5.8, 16, 1);
  for (int s : {-1, 1}) {
    V d = Y * s;
    rod(c + d * 34, c + d * 52, 17, 28, 2);
    rod(c + d * 61, c + d * 65, 13, 24, 1);
    rod(c + d * 65, c + d * 74, 10.7, 6, 1);
    rod(c + d * 74, c + d * 77, 7, 16, 1);
  }
  for (int i = 0; i < 32; i++) {
    double a = (i + .5) * pi / 16, b = a + ((i % 4 < 2) ? 1 : -1) * pi * 2 / 8;
    V d = Y * (i % 2 ? 1 : -1), p = c + d * 30 + rad(b) * 27,
      q = c + rad(a) * 305;
    rod(p, q, 1.37, 8);
    rod(q + (p - q).unit() * 14, q, 2.45, 8);
    ball(p + d * 2, 2.3, 8);
  }
  // Curved rolled mudguard
  double start = (back ? -14 : 75) * D, stop = (back ? 177 : 194) * D;
  Ring last;
  for (int i = 0; i <= 96; i++) {
    V e = rad(start + (stop - start) * i / 96);
    Ring a;
    for (int j = 0; j < 24; j++) {
      double t = (j < 12 ? j : 23 - j) / 11. * 2 - 1;
      a.push_back(
          vertex(c + Y * (t * 34) + e * (360 - 13 * t * t + (j < 12 ? 0 : 4))));
    }
    if (i)
      join(last, a, true);
    else
      for (int k = 0; k < 11; k++)
        face(a[k], a[k + 1], a[22 - k], a[23 - k]);
    last = a;
  }
  for (int k = 0; k < 11; k++)
    face(last[k], last[23 - k], last[22 - k], last[k + 1]);
  // Rolled longitudinal edges of the fenders
  for (int s : {-1, 1}) {
    Path lip;
    for (int k = 0; k <= 96; k++)
      lip.push_back(c + Y * (s * 33.5) +
                    rad(start + (stop - start) * k / 96) * 349.3);
    tube(lip, 2.5, 10, 0);
  }
  double angle = (back ? 157 : 183) * D;
  V e = rad(angle), p = c + e * 366;
  tube({p - e * 13 - Y * 35, p - e * 3 - Y * 34, p - Y * 27, p + Y * 27,
        p - e * 3 + Y * 34, p - e * 13 + Y * 35},
       4, 12, 3);
  for (int s : {-1, 1}) {
    V d = Y * s, a = c + d * 59, b = p - e * 11 + d * 35;
    rod(a, b, 4, 12);
    rod(b, b + (a - b) * .046, 4.8, 14, .7);
    rod(a, a + (b - a) * .1, 5.5, 12, 1);
    ball(b, 4);
  }
}
void frame() {
  rod(bb, seat + S * 28, 17, 32);
  rod(seat, head, 16, 32);
  rod(bb, head - H * 43, 18, 32);
  turn(head, H,
       {{-86, 20},
        {-82, 25},
        {-79, 26},
        {-72, 26},
        {-70, 22},
        {43, 22},
        {45, 26},
        {53, 26},
        {56, 20},
        {67, 20},
        {70, 16}},
       36);
  rod(bb - Y * 45, bb + Y * 45, 29, 36, 2);
  for (int s : {-1, 1}) {
    V d = Y * s, p = rear + d * 55, q = front + d * 55;
    tube({bb + d * 20, {400, s * 32., 295}, {275, s * 58., 310}, p - Z * 14},
         13, 20, 4, 9);
    tube({p + Z * 12, {110, 61. * s, 498}, {220, 44. * s, 634}, seat + d * 6},
         8.7, 18, 4, 10);
    rod(p - d * 6, p + d * 6, 23, 28, 2);
    rod(q - d * 6, q + d * 6, 19, 28, 2);
    V crown = head - H * 99;
    tube({crown + d * 23,
          crown + d * 45 - Z * 37,
          {1100, 49. * s, 535},
          {1152, s * 51., 418},
          q},
         19, 24, 6, 10);
  }
  V a = head - H * 84;
  rod(a, a - H * 35, 21, 28, 3);
  rod(a - H * 18 - Y * 40, a - H * 18 + Y * 40, 20, 28, 6);
  turn(
      seat, S,
      {{14, 21}, {16, 23}, {31, 23}, {33, 16}, {110, 16}, {112, 23}, {124, 23}},
      28);
  rod(seat + S * 23 - X * 18 - Y * 20, seat + S * 23 - X * 18 + Y * 20, 9, 20,
      1);
  V clamp = seat + S * 23 - X * 18;
  rod(clamp - Y * 24, clamp + Y * 24, 6.8, 6, 1);
  rod(clamp - Y * 25, clamp + Y * 25, 4, 16, .5);
}
V bar{1085, 0, 954}, saddle{270, 0, 940};
V cables[2];
void cockpit() {
  V a = head + H * 63;
  tube({a, head + H * 120, head + H * 136, bar - X * 35 - Z * 23, bar}, 16, 28,
       5);
  rod(bar - Y * 18, bar + Y * 18, 25, 32, 3);
  V bolt = bar + X * 10 - Z * 19;
  rod(bolt - Y * 19, bolt + Y * 19, 9, 20, 1);
  rod(bolt - Y * 22, bolt + Y * 22, 6, 6, 1);
  for (int s : {-1, 1}) {
    V d = Y * s, u = (d - X * .25 - Z * .076).unit(),
      p = bar + d * 309 - X * 53 + Z * 61;
    tube({bar, bar + d * 91, bar + d * 138 - X * 4 + Z * 8,
          bar + d * 235 - X * 23 + Z * 54, p, p + u * 132},
         14, 28);
    turn(p, u,
         {{-10, 17},
          {-7, 20},
          {12, 20},
          {15, 17},
          {19, 17},
          {21, 20},
          {128, 20},
          {129, 19},
          {131, 19},
          {132, 20},
          {135, 19},
          {138, 15}},
         32);
    V q = p + X * 32 - Z * 50;
    tube({p, p + X * 5 - Z * 27, q}, 11, 18);
    rod(q - d * 12, q + d * 19, 12, 20, 2);
    rod(p - Z * 20 - X * 11, p - Z * 20 + X * 15, 6, 16, 1);
    rod(p - Z * 20 - X * 14, p - Z * 20 + X * 17, 4, 6, .5);
    rod(p - Z * 20 - d * 12 + X * 5, p - Z * 20 + d * 12 + X * 5, 6.4, 16, 1);
    rod(p - Z * 20 - d * 14 + X * 5, p - Z * 20 + d * 14 + X * 5, 4.4, 6, .6);
    tube({q, q + d * 42 + Z * 3, q + d * 100 - X * 6 - Z * 9,
          q + d * 145 - X * 10 - Z * 31},
         8, 16, 6, 6);
    ball(q + d * 145 - X * 10 - Z * 31, 7);
    rod(q - d * 26, q, 8, 18, 2);
    cables[s > 0] = q - d * 26;
  }
}
void seating() {
  V base = seat + S * 125;
  rod(base - Y * 34 + Z * 11, base + Y * 34 + Z * 11, 7, 6, 1);
  rod(base - Y * 36 + Z * 11, base + Y * 36 + Z * 11, 4.8, 16, .7);
  rod(base, base + Z * 21, 18, 24, 2);
  rod(base - Y * 30 + Z * 12, base + Y * 30 + Z * 12, 12, 20, 2);
  for (int s : {-1, 1}) {
    V d = Y * s;
    V spring = saddle - X * 87 + d * 48 - Z * 55;
    Path coil;
    for (int k = 0; k <= 72; k++) {
      double a = k * pi / 12;
      coil.push_back(spring + X * (10 * cos(a)) + Y * (10 * sin(a)) +
                     Z * (k * .39));
    }
    tube(coil, 2.2, 10, 0);
    rod(spring - Z * 2, spring + Z * 2, 12, 24, 1);
    rod(spring + Z * 26, spring + Z * 30, 12, 24, 1);
    tube({saddle - X * 137 + d * 64 - Z * 14, saddle - X * 88 + d * 48 - Z * 55,
          base + d * 19 + Z * 12, saddle + X * 52 + d * 17 - Z * 50,
          saddle + X * 128 + d * 10 + Z * 2},
         5, 16);
  }
  Path stations = smooth({{-157, 2, 11},
                          {-152, 49, 7},
                          {-131, 91, 6},
                          {-91, 104, 4},
                          {-45, 91, -4},
                          {14, 59, 1},
                          {71, 41, 7},
                          {130, 35, 10},
                          {155, 23, 9},
                          {164, 2, 7}},
                         5);
  Ring last;
  for (auto [x, w, h] : stations) {
    double t = (x + 157) / 321,
           th = (39 - 17 * t) *
                min(1., sqrt(max(0., 1 - pow(2 * t - 1, 12))) + .08);
    Ring a = ring(48, [&](double v) {
      double y = copysign(pow(abs(cos(v)), .8), cos(v));
      return saddle + V{x, w * y,
                        h + th * copysign(pow(abs(sin(v)), .82), sin(v)) -
                            9 * y * y * min(1., w / 42)};
    });
    if (last.empty())
      cap(a, true);
    else
      join(last, a);
    last = a;
  }
  cap(last, false);
  for (int s : {-1, 1})
    for (V p : Path{{-90, 102, -8}, {-135, 83, 0}, {117, 36, 4}}) {
      p.y *= s;
      ball(saddle + p, 8, 20, Y, .52);
    }
}
void gear(V c, int teeth, double R, bool big, double phase) {
  double ri = R - (big ? 15 : 10);
  turn(c, Y,
       {{-4, ri + 1},
        {-4, R - 4},
        {-3, R - 3},
        {3, R - 3},
        {4, R - 4},
        {4, ri + 1},
        {3, ri},
        {-3, ri}},
       160, true);
  for (int i = 0; i < teeth; i++) {
    double a = phase + (i + .5) * 2 * pi / teeth;
    V d = rad(a), e = d.cross(Y);
    Ring last;
    for (auto [h, r] :
         Profile{{-6, 6.2}, {-3, 5.3}, {-.5, 3.6}, {3.5, 2.6}, {4.3, 2}}) {
      auto section = ring(12, [&](double t) {
        return c + d * (R + h) +
               Y * (min(3., r) * copysign(sqrt(abs(cos(t))), cos(t))) +
               e * (r * copysign(sqrt(abs(sin(t))), sin(t)));
      });
      if (last.empty())
        cap(section, true);
      else
        join(last, section);
      last = section;
    }
    cap(last, false);
  }
  rod(c - Y * 7, c + Y * 7, big ? 27 : 22, 48, 2);
  if (!big) {
    rod(c - Y * 3, c + Y * 3, ri + 1, 48, 1);
    return;
  }
  for (int i = 0; i < 5; i++) {
    V d = rad(1.57 + i * 2 * pi / 5), e = d.cross(Y);
    Ring last;
    for (auto [h, r] : Profile{{17, 21},
                               {23, 17},
                               {30, 13},
                               {37, 10.7},
                               {47, 9.5},
                               {57, 10},
                               {65, 12},
                               {70, 15},
                               {73, 19},
                               {74.5, 24},
                               {76, 26}}) {
      auto section = ring(24, [&](double t) {
        return c + d * h + Y * (6 * copysign(pow(abs(cos(t)), .4), cos(t))) +
               e * (r * copysign(pow(abs(sin(t)), .4), sin(t)));
      });
      if (last.empty())
        cap(section, true);
      else
        join(last, section);
      last = section;
    }
    cap(last, false);
    V p = c + d * (R - 21);
    rod(p - Y * 9, p, 7.6, 24, 1);
    rod(p - Y * 10, p - Y * 9, 5, 20, .4);
    rod(p - Y * 11, p - Y * 10, 3.6, 6, .3);
  }
}
void transmission() {
  V a = rear - Y * 47, b = bb - Y * 47, u = (b - a).unit(), v = u.cross(Y);
  double L = (b - a).len(), pitch = 16;
  // Common external tangents and wrapping arcs
  double R, r, t, l, total;
  for (int k = 0; k < 8; k++) {
    R = 36 * pitch / (2 * pi);
    r = 16 * pitch / (2 * pi);
    t = acos((r - R) / L);
    l = L * sin(t);
    total = 2 * (l + t * R + (pi - t) * r);
    pitch = total / 96;
  }
  double phi = atan2(u.z, u.x) + t;
  gear(a, 16, r, false, phi);
  gear(b, 36, R, true, phi + fmod(l, pitch) / R);
  auto pos = [&](double s) {
    auto e = [&](double x) { return u * cos(x) + v * sin(x); };
    if (s < l)
      return a + e(t) * r + (u * sin(t) - v * cos(t)) * s;
    s -= l;
    if (s < 2 * t * R)
      return b + e(t - s / R) * R;
    s -= 2 * t * R;
    if (s < l)
      return b + e(-t) * R - (u * sin(t) + v * cos(t)) * s;
    return a + e(-t - (s - l) / r) * r;
  };
  for (int i = 0; i < 96; i++) {
    V p = pos(i * pitch), q = pos((i + 1) * pitch), d = (q - p).unit(),
      e = d.cross(Y);
    rod(p - Y * 8.8, p + Y * 8.8, 2.65, 12, .45);
    rod(p - Y * 5, p + Y * 5, 4, 12);
    for (int sign : {1, -1}) {
      V h = Y * (sign * (i % 2 ? 6.75 : 4.55));
      Ring last;
      for (auto [x, w] : Profile{{-1, 5.7}, {-.8, 6}, {.8, 6}, {1, 5.7}}) {
        Ring a;
        for (int k = 0; k < 2; k++) {
          V center = (k ? q : p) + h + Y * x;
          for (int j = 0; j <= 8; j++) {
            double ang = (k * pi) + j * pi / 8;
            a.push_back(vertex(center + (e * cos(ang) - d * sin(ang)) * w));
          }
          a.push_back(
              vertex((p + q) * .5 + h + Y * x + e * (k ? 1 : -1) * (w - 1.6)));
        }
        if (last.empty()) {
          int mid = vertex((p + q) * .5 + h - Y);
          for (int j = 0; j < 20; j++)
            face(mid, a[j], a[(j + 1) % 20]);
        } else
          join(last, a, true);
        last = a;
      }
      int mid = vertex((p + q) * .5 + h + Y);
      for (int j = 0; j < 20; j++)
        face(mid, last[(j + 1) % 20], last[j]);
    }
  }
}
void platform(V c) {
  // Raised edges of a cast pedal
  for (int s : {-1, 1}) {
    Ring first, last;
    for (auto [h, k] : Profile{{7, -1},
                               {8, 0},
                               {12, 0},
                               {13, -1},
                               {13, -10},
                               {12, -11},
                               {8, -11},
                               {7, -10}}) {
      Ring a;
      for (int i = 0; i < 4; i++) {
        V u{cos(i * pi / 2), sin(i * pi / 2)}, v = Z.cross(u);
        for (int j = 0; j <= 6; j++) {
          double t = j * pi / 12;
          a.push_back(vertex(c + Z * (s * h) + u * 34 + v * 33 +
                             (u * cos(t) + v * sin(t)) * (13 + k)));
        }
      }
      if (last.empty())
        first = a;
      else
        join(last, a, s < 0);
      last = a;
    }
    join(last, first, s < 0);
    for (int t : {-1, 1}) {
      V p = c + X * (38 * s) + Y * (37 * t);
      rod(p - Z * 12, p + Z * 12, 8.2, 16, 1);
      rod(p - Z * 15, p + Z * 15, 3.6, 8, .4);
    }
    for (V axis : Path{X, Y}) {
      V p = c + axis * (40 * s);
      rod(p - Z * 10, p + Z * 10, 5.2, 16);
      rod(p - Z * 15, p + Z * 15, 3.1, 8, .3);
    }
  }
}
void pedals() {
  rod(bb - Y * 78, bb + Y * 78, 12, 28, 1);
  for (int s : {-1, 1}) {
    V d = Y * s, p = bb + d * 63, q = p + V{-127., 0, 146.} * s,
      u = (q - p).unit();
    tube({p, p + u * 31 + d * 4, p + u * 110 + d * 14, q + d * 12}, 19, 24, 6,
         12);
    q = q + d * 12;
    rod(p - d * 13, p + d * 14, 21, 32, 4);
    rod(p + d * 13, p + d * 16, 12.6, 32, 1);
    rod(p + d * 16, p + d * 19, 9.8, 24, 1);
    rod(q - d * 10, q + d * 12, 15, 28, 2);
    V c = q + d * 53;
    rod(q, c + d * 53, 7.5, 20, 1);
    rod(c - d * 48, c + d * 48, 12, 24, 2);
    platform(c);
  }
}
void bezier(V a, V b, V c, V d, double r) {
  Path p;
  for (int j = 0; j <= 36; j++) {
    double t = j / 36., s = 1 - t;
    p.push_back(a * (s * s * s) + b * (3 * t * s * s) + c * (3 * t * t * s) +
                d * (t * t * t));
  }
  tube(p, r, 16, 0);
}
void brakes() {
  for (bool back : {false, true}) {
    V c = back ? rear : front, u = rad((back ? 60 : 100) * D),
      w = Z.cross(Y) * u.z + Z * u.x;
    V center = c + u * 374;
    V anchor = back ? rear + (seat - rear) * .725 : head - H * 98;
    rod(anchor - Y * 39, anchor + Y * 39, 9, 18, 1);
    rod(anchor, center, 10, 20, 1);
    for (int s : {-1, 1}) {
      V d = Y * s, p = c + u * 309 + d * 47;
      tube({p, p + u * 15 + w * 4, p + u * 36 + w * 8,
            center + d * 43 - u * 15 + w * 6, center + d * 24, center - d * 12},
           8, 16);
      rod(p - d * 15, p + d * 11, 14, 24, 2);
      rod(p + d * 10, p + d * 13, 9.3, 20, 1);
      rod(p + d * 13, p + d * 16, 8, 6, 1);
      rod(p + d * 15, p + d * 17, 5, 16, 1);
      V b = c + u * 309 + d * 21;
      rod(p, b, 6, 16);
      rod(b - w * 26, b + w * 26, 8, 16, 2);
    }
    V pivot = center - Y * 42 - u * 14 + w * 6;
    rod(pivot - w * 12, pivot + w * 12, 8, 16, 1);
    rod(pivot - Y * 5, pivot - Y * 12, 8, 24, 1);
    rod(pivot - Y * 11, pivot - Y * 15, 5.7, 6, .7);
    V end = center - Y * 37 + u * 25;
    rod(pivot, end - u * 12, 6, 14);
    turn(end, u, {{-25, 9}, {-15, 9}, {-14, 6}, {-5, 6}, {-4, 8}, {1, 8}}, 16);
    if (back) {
      V b = seat - Y * 17 - Z * 4, e = head - Y * 17 - X * 173 - Z * 9;
      tube({end, end + u * 23, b - X * 63 - Z * 9, b, b + X * 124 + Z * 3,
            e - X * 107 - Z * 3, e},
           3.4, 12, 6);
      bezier(e, e + X * 180 + Z * 5, cables[0] + X * 91 + Y * 86 + Z * 7,
             cables[0], 3.4);
      for (double f : {.165, .77}) {
        V t = seat + (head - seat) * f;
        rod(t - X * 8, t + X * 8, 18, 24, 1);
        rod(t - Y * 17 - X * 8 - Z * 4, t - Y * 17 + X * 8 - Z * 4, 6, 12, 1);
      }
    } else
      bezier(end, end + u * 123 - Y * 13, cables[1] - Y * 105 - X * 15 - Z * 5,
             cables[1], 3.4);
  }
  V m = {354, 0, 264};
  rod(m - Y * 41, m + Y * 55, 10, 16, 1);
  rod(m + Y * 45, m + Y * 45 + Z * 48, 10);
  m = m + Y * 58;
  rod(m - Y * 14, m + Y * 11, 17, 16, 2);
  V foot = {49, 74, 253};
  rod(m, foot, 9, 16);
  rod(foot, foot + X * 32 + Z * 6, 11, 18, 2);
  rod(m, m - X * 70 - Z * 3, 13, 18, 2);
}
int main() {
  wheel(rear, true);
  wheel(front, false);
  frame();
  cockpit();
  seating();
  transmission();
  pedals();
  brakes();
}
