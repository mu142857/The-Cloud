// 车开快了，窗外横着糊开。out、near 两个 shader 共用，算法和 tools/oscar_metro_fast.py 的 gate() 一样，改一处要改两处。
// 盖住的比例过了门槛才算「有」。门槛按行定，一到三行一组，横着几百格换一个数，跟着那层东西一起走：糊出来是一条条硬边横条，长短粗细都不一样，不是半透明的灰。
// 糊得少的时候门槛都是一半，所以是一点点糊开的，没有哪一格突然变样。
uint pcg(uint n) {
	n = n * 747796405u + 2891336453u;
	uint w = ((n >> ((n >> 28u) + 4u)) ^ n) * 277803737u;
	return (w >> 22u) ^ w;
}

float rnd(int n) {
	return float(pcg(uint(n)) & 65535u) / 65536.0;
}

float gate(float reach, float wx, int y, int salt) {
	int three = y / 3;
	int g = (rnd(three + 911 + salt) < 0.5 ? three * 3 : y) + salt * 1031;
	float wide = 130.0 + floor(rnd(g + 5003) * 330.0);
	int cell = int(floor((wx + floor(rnd(g + 7001) * 997.0)) / wide)) & 65535;
	return 0.5 + (rnd(g * 65536 + cell) - 0.5) * 0.92 * clamp((reach - 1.0) / 30.0, 0.0, 1.0);
}
