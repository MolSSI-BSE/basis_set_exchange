# Copyright (c) 2017-2022 The Molecular Sciences Software Institute, Virginia Tech
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions
# are met:
#
# 1. Redistributions of source code must retain the above copyright
# notice, this list of conditions and the following disclaimer.
#
# 2. Redistributions in binary form must reproduce the above copyright
# notice, this list of conditions and the following disclaimer in the
# documentation and/or other materials provided with the distribution.
#
# 3. Neither the name of the copyright holder nor the names of its
# contributors may be used to endorse or promote products derived
# from this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS
# FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE
# COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT,
# INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING,
# BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
# LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
# CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
# LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN
# ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
# POSSIBILITY OF SUCH DAMAGE.

'''
Tests for the calendar option of get_basis
'''

import pytest

import basis_set_exchange as bse
from basis_set_exchange import curate, manip

# Stored calendar basis sets, taken from the original BSE
stored_sets = [('jul', 'D'), ('jul', 'T'), ('jul', 'Q'), ('jun', 'D'), ('jun', 'T'), ('jun', 'Q'), ('may', 'T'),
               ('may', 'Q'), ('apr', 'Q')]


@pytest.mark.parametrize('month,zeta', stored_sets)
@pytest.mark.parametrize('parent,elements', [('aug-cc-pV{}Z', 'H-Mg'), ('aug-cc-pV({}+d)Z', 'Al-Ar')])
def test_calendar_stored(month, zeta, parent, elements):
    '''The stored sets are reproduced from the basis sets they were made from'''

    stored = bse.get_basis('{}-cc-pV({}+d)Z'.format(month, zeta), version=0, elements=elements)
    new = bse.get_basis(parent.format(zeta), version=0, elements=elements, calendar=month)

    # The stored sets have free primitives removed from the contractions
    stored = manip.make_general(manip.optimize_general(stored))
    new = manip.make_general(manip.optimize_general(new))
    assert curate.compare_basis(new, stored, rel_tol=1e-3)


def test_calendar_name():
    bs = bse.get_basis('aug-cc-pvtz', calendar='JUN')
    assert bs['name'] == 'jun-cc-pVTZ'
    assert 'jun-cc-pVTZ' in bse.get_basis('aug-cc-pvtz', calendar='jun', fmt='nwchem')


def test_calendar_selection():
    '''Selecting elements does not change the result'''

    full = bse.get_basis('aug-cc-pvtz', calendar='apr')
    for el in ['1', '8', '26']:
        assert bse.get_basis('aug-cc-pvtz', calendar='apr', elements=el)['elements'][el] == full['elements'][el]


@pytest.mark.parametrize('name', ['cc-pvtz', 'd-aug-cc-pvtz', 'aug-cc-pvtz-rifit', 'jul-cc-pv(t+d)z'])
def test_calendar_not_aug(name):
    with pytest.raises(RuntimeError, match='can only be made from aug-'):
        bse.get_basis(name, calendar='jul')


def test_calendar_invalid_month():
    with pytest.raises(RuntimeError, match='not valid'):
        bse.get_basis('aug-cc-pvtz', calendar='dec')


def test_calendar_no_parent():
    with pytest.raises(RuntimeError, match='there is no'):
        bse.get_basis('aug-cc-pv7z', calendar='jun')


def test_calendar_keeps_core_functions():
    '''The outermost f function of Ga is core-correlating, but that of Cu is diffuse'''

    with pytest.raises(RuntimeError, match='non-diffuse f function'):
        bse.get_basis('aug-cc-pwcvdz-pp', calendar='jun', elements='Ga')
    bse.get_basis('aug-cc-pwcvdz-pp', calendar='jun', elements='Cu')
