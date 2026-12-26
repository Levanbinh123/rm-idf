
from rm import Mining
import random
import math
import collections


class PUCC_IDF(Mining):

    def __init__(
        self,
        dataset,
        mpr=0,
        access_matrix='upa',
        minimum='len',
        selection='first'
    ):
        super().__init__(dataset)

        self._mpr = len(self._permissions) if mpr == 0 else mpr

        # Ma trận dùng để tính IDF
        self._idf_matrix = (
            self._pua if access_matrix == 'upa' else self._unc_pua
        )

        # Sử dụng UPA gốc hoặc UPA chưa được phủ
        assert access_matrix.lower() in ('upa', 'uncupa'), \
            'Access matrix not recognized'

        self._matrix = (
            self._upa if access_matrix == 'upa' else self._unc_upa
        )

        # Tính IDF
        self._compute_idf()

        # Chọn user theo số lượng permission hoặc tổng IDF
        assert minimum in ('len', 'idf'), \
            'minimum selection not recognized'

        if minimum == 'len':
            self._minimum = lambda u: len(self._matrix[u])
            self._min = 'len'
        else:
            self._minimum = lambda u: sum(
                self._p_IDF[p] for p in self._matrix[u]
            )
            self._min = 'idf'

        # Chọn permission
        assert selection in ('first', 'rnd', 'idf'), \
            'Permission selection criterion not valid'

        if selection == 'first':
            self._selection = self._first

        elif selection == 'rnd':
            self._selection = self._random

        elif selection == 'idf':
            self._selection = self._idf

    def _compute_idf(self):
        # Permission xuất hiện ở càng ít user thì IDF càng cao
        self._p_IDF = {
            p: -math.log(
                len(self._idf_matrix[p]) / len(self._unc_users),
                2
            )
            for p in self._idf_matrix
        }

        # Tính tổng IDF của permission trên từng user
        self._sumIDF = dict()

        for u in self._unc_users:
            self._sumIDF[u] = sum(
                self._p_IDF[p] for p in self._matrix[u]
            )

    def _first(self, prms):
        # Chọn mpr permission đầu tiên
        return (
            prms
            if len(prms) <= self._mpr
            else set(sorted(prms)[:self._mpr])
        )

    def _random(self, prms):
        # Chọn ngẫu nhiên mpr permission
        return (
            prms
            if len(prms) <= self._mpr
            else set(random.sample(sorted(prms), self._mpr))
        )

    def _idf(self, prms):
        # Chọn mpr permission có IDF thấp nhất
        if len(prms) <= self._mpr:
            return prms

        inv_idf = collections.defaultdict(list)

        for p in prms:
            inv_idf[self._p_IDF[p]].append(p)

        tmp_prms = []

        for idf in sorted(inv_idf):
            tmp_prms.extend(sorted(inv_idf[idf]))

        return set(tmp_prms[:self._mpr])

    def _pick_role(self):
        # Chọn user có tiêu chí nhỏ nhất
        u = min(self._unc_users, key=self._minimum)

        # Chọn permission cho role
        prms = self._selection(self._unc_upa[u])

        # Tìm các user có đầy đủ permission được chọn
        usrs = {
            u for u in self._unc_users
            if prms <= self._matrix[u]
        }

        return usrs, prms

    def mine(self):
        # Tiếp tục tạo role cho đến khi không còn user chưa được phủ
        while self._unc_users:

            usrs, prms = self._pick_role()

            self._update_ua_pa(usrs, prms)

            self._update_unc(usrs, prms)

            # Nếu dùng ma trận chưa được phủ thì tính lại IDF
            if self._matrix is self._unc_upa:
                self._compute_idf()


class PUCC_R(PUCC_IDF):

    def __init__(self, dataset, mpr=0):
        super().__init__(dataset, mpr)

    def _pick_role(self):

        u = min(
            self._unc_users,
            key=lambda u: len(self._upa[u])
        )

        prms = self._first(self._unc_upa[u])

        usrs = {
            u for u in self._unc_users
            if prms <= self._upa[u]
        }

        return usrs, prms


class PUCC_C(PUCC_IDF):

    def __init__(self, dataset, mpr=0):
        super().__init__(dataset, mpr)

        self._g = 0

    def _pick_role(self):

        # Permission được gán cho ít user nhất
        p_m, usrs = min(
            [
                (p, self._unc_pua[p])
                for p in self._unc_permissions
            ],
            key=lambda t: len(t[1])
        )

        # Tìm các permission được gán cho toàn bộ user trong usrs
        all_prms = [
            p for p in self._unc_permissions
            if p != p_m and usrs <= self._pua[p]
        ]

        prms = set(all_prms[:self._mpr - 1]).union({p_m})

        usrs = usrs.intersection(self._unc_users)

        return usrs, prms
