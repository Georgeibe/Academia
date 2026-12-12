"""Visual diagrams for the hardest constructions, inserted by handouts_build.py as the 2nd intro block.
Each diagram: boxes in the role colours of the site (.syn --r-* variables), an example line and its translation."""
import html

LBL = {'en': 'Diagram', 'ru': 'Схема', 'ka': 'სქემა'}

def box(x, y, w, h, role, top, bottom, dashed=False):
    role = {'isubj': 'subj', 'ipred': 'pred'}.get(role, role)
    d = ' stroke-dasharray="5 4"' if dashed else ''
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="var(--r-{role})" fill-opacity=".12" stroke="var(--r-{role})" stroke-width="1.6"{d}/>'
            f'<text x="{x + w / 2}" y="{y + 22}" text-anchor="middle" class="sg">{html.escape(top)}</text>'
            f'<text x="{x + w / 2}" y="{y + 42}" text-anchor="middle" class="sl">{html.escape(bottom)}</text>')

def bracket(x, y, w, h, label):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="none" stroke="currentColor" stroke-opacity=".45" stroke-width="1.2" stroke-dasharray="3 3"/>'
            f'<text x="{x + 10}" y="{y - 6}" class="sl">{html.escape(label)}</text>')

def arrow(x1, y1, x2, y2, label=''):
    t = f'<text x="{(x1 + x2) / 2}" y="{min(y1, y2) - 6}" text-anchor="middle" class="sl">{html.escape(label)}</text>' if label else ''
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="currentColor" stroke-opacity=".6" stroke-width="1.4" marker-end="url(#ah)"/>{t}'

def svg(body, w=640, h=170, ex='', tr=''):
    return (f'<figure class="schema"><svg viewBox="0 0 {w} {h}" role="img" xmlns="http://www.w3.org/2000/svg">'
            '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="currentColor" fill-opacity=".6"/></marker></defs>'
            f'{body}</svg><figcaption><span lang="grc">{html.escape(ex)}</span><br>{html.escape(tr)}</figcaption></figure>')

T = {  # per language labels
    'aci': {
        'en': ('verb of saying / thinking', 'construction = object', 'subject: accusative', 'infinitive', 'λέγει', 'Κῦρον', 'ἥκειν', 'he says that Cyrus has come'),
        'ru': ('глагол речи / мысли', 'оборот = дополнение', 'подлежащее: винит. п.', 'инфинитив', 'λέγει', 'Κῦρον', 'ἥκειν', 'он говорит, что Кир пришёл'),
        'ka': ('თქმის / ფიქრის ზმნა', 'ბრუნვა = დამატება', 'ქვემდებარე: ბრალდ.', 'ინფინიტივი', 'λέγει', 'Κῦρον', 'ἥκειν', 'ამბობს, რომ კვიროსი მოვიდა')},
    'nci': {
        'en': ('subject: nominative', 'personal verb', 'infinitive', 'one subject for both', 'Κῦρος', 'λέγεται', 'ἥκειν', 'Cyrus is said to have come'),
        'ru': ('подлежащее: им. п.', 'личный глагол', 'инфинитив', 'общее подлежащее', 'Κῦρος', 'λέγεται', 'ἥκειν', 'говорят, что Кир пришёл (букв. Кир говорится прийти)'),
        'ka': ('ქვემდებარე: სახელ.', 'პირიანი ზმნა', 'ინფინიტივი', 'საერთო ქვემდებარე', 'Κῦρος', 'λέγεται', 'ἥκειν', 'ამბობენ, რომ კვიროსი მოვიდა')},
    'gen_abs': {
        'en': ('genitive absolute', 'subject: genitive', 'participle: genitive', 'main clause', 'subject + verb', 'not linked grammatically', 'τοῦ ἡλίου', 'δύνοντος', 'ἀπῆλθον', 'when the sun was setting, they went away'),
        'ru': ('родительный самостоятельный', 'подлежащее: род. п.', 'причастие: род. п.', 'главное предложение', 'подлежащее + сказуемое', 'грамматически не связан', 'τοῦ ἡλίου', 'δύνοντος', 'ἀπῆλθον', 'когда солнце садилось, они ушли'),
        'ka': ('დამოუკიდებელი ნათესაობითი', 'ქვემდებარე: ნათ.', 'მიმღეობა: ნათ.', 'მთავარი წინადადება', 'ქვემდებარე + შემასმენელი', 'გრამატიკულად დაუკავშირებელი', 'τοῦ ἡλίου', 'δύνοντος', 'ἀπῆλθον', 'როცა მზე ჩადიოდა, ისინი წავიდნენ')},
    'acc_abs': {
        'en': ('accusative absolute', 'impersonal participle', 'neuter accusative sg.', 'infinitive', 'main clause', 'ἐξὸν', 'μένειν', 'ἀπῆλθεν', 'although he could stay, he went away'),
        'ru': ('винительный самостоятельный', 'безличное причастие', 'вин. п. ед. ч. ср. р.', 'инфинитив', 'главное предложение', 'ἐξὸν', 'μένειν', 'ἀπῆλθεν', 'хотя можно было остаться, он ушёл'),
        'ka': ('დამოუკიდებელი ბრალდებითი', 'უპირო მიმღეობა', 'ბრალდ. მხ. საშ. სქესი', 'ინფინიტივი', 'მთავარი წინადადება', 'ἐξὸν', 'μένειν', 'ἀπῆλθεν', 'თუმცა შეეძლო დარჩენა, წავიდა')},
    'rel_attr': {
        'en': ('antecedent', 'case of the main clause', 'relative pronoun', 'expected case: accusative', 'takes the antecedent’s case', 'τῶν πόλεων', 'ὧν', '(= ἃς) ἔχει', 'of the cities which he holds'),
        'ru': ('антецедент', 'падеж главного предложения', 'относительное местоимение', 'ожидаемый падеж: винит.', 'принимает падеж антецедента', 'τῶν πόλεων', 'ὧν', '(= ἃς) ἔχει', 'из городов, которыми он владеет'),
        'ka': ('ანტეცედენტი', 'მთავარი წინადადების ბრუნვა', 'მიმართებითი ნაცვალსახელი', 'მოსალოდნელი ბრუნვა: ბრალდ.', 'იღებს ანტეცედენტის ბრუნვას', 'τῶν πόλεων', 'ὧν', '(= ἃς) ἔχει', 'იმ ქალაქთაგან, რომლებსაც ფლობს')},
}

def build(code, l):
    t = T[code][l]
    if code == 'aci':
        verb, cons, s_, inf, gv, gs, gi, tr = t
        b = box(20, 60, 170, 56, 'pred', gv, verb) + arrow(194, 88, 246, 88) + bracket(250, 40, 370, 96, cons) \
            + box(266, 60, 160, 56, 'isubj', gs, s_, True) + box(442, 60, 162, 56, 'ipred', gi, inf, True)
        return svg(b, 640, 150, f'{gv} {gs} {gi}', tr)
    if code == 'nci':
        s_, pv, inf, share, gs, gv, gi, tr = t
        b = box(20, 70, 170, 56, 'subj', gs, s_) + box(235, 70, 170, 56, 'pred', gv, pv) + box(450, 70, 170, 56, 'ipred', gi, inf, True) \
            + f'<path d="M105 66 C 105 20, 535 20, 535 66" fill="none" stroke="var(--r-subj)" stroke-width="1.4" stroke-dasharray="4 3" marker-end="url(#ah)"/>' \
            + f'<text x="320" y="30" text-anchor="middle" class="sl">{html.escape(share)}</text>' + arrow(192, 98, 231, 98) + arrow(407, 98, 446, 98)
        return svg(b, 640, 150, f'{gs} {gv} {gi}', tr)
    if code == 'gen_abs':
        name, s_, p_, mc, mcl, nl, gs, gp, gm, tr = t
        b = bracket(14, 40, 352, 96, name) + box(28, 60, 160, 56, 'isubj', gs, s_, True) + box(196, 60, 156, 56, 'ipred', gp, p_, True) \
            + f'<line x1="384" y1="40" x2="384" y2="136" stroke="currentColor" stroke-opacity=".4" stroke-width="1.2"/>' \
            + f'<text x="384" y="156" text-anchor="middle" class="sl">{html.escape(nl)}</text>' + box(404, 60, 220, 56, 'pred', gm, mc + ': ' + mcl)
        return svg(b, 640, 170, f'{gs} {gp}, {gm}', tr)
    if code == 'acc_abs':
        name, ip, form, inf, mc, gp, gi, gm, tr = t
        b = bracket(14, 40, 352, 96, name) + box(28, 60, 160, 56, 'ipred', gp, ip + ', ' + form if len(ip + form) < 22 else ip, True) \
            + box(196, 60, 156, 56, 'ipred', gi, inf, True) \
            + f'<text x="108" y="150" text-anchor="middle" class="sl">{html.escape(form)}</text>' \
            + f'<line x1="384" y1="40" x2="384" y2="136" stroke="currentColor" stroke-opacity=".4" stroke-width="1.2"/>' + box(404, 60, 220, 56, 'pred', gm, mc)
        return svg(b, 640, 160, f'{gp} {gi}, {gm}', tr)
    if code == 'rel_attr':
        ant, antc, rel, exp, takes, ga, gr, gv, tr = t
        b = box(20, 70, 190, 56, 'attr', ga, ant + ' · ' + antc if len(ant + antc) < 24 else ant) + box(300, 70, 150, 56, 'obj', gr, rel) \
            + f'<text x="115" y="146" text-anchor="middle" class="sl">{html.escape(antc)}</text>' \
            + f'<text x="375" y="146" text-anchor="middle" class="sl">{html.escape(exp)}</text>' \
            + f'<path d="M212 98 L 296 98" stroke="var(--r-attr)" stroke-width="1.6" marker-end="url(#ah)"/>' \
            + f'<text x="255" y="56" text-anchor="middle" class="sl">{html.escape(takes)}</text>' + box(470, 70, 150, 56, 'pred', gv, '')
        return svg(b, 640, 160, f'{ga} {gr} {gv}', tr)

HID = {'aci': 'acc_inf', 'nci': 'nom_inf', 'gen_abs': 'gen_abs', 'acc_abs': 'acc_abs', 'rel_attr': 'rel_attr'}
SCHEMAS = {HID[code]: {l: build(code, l) for l in ('en', 'ru', 'ka')} for code in T}

def insert(H):
    """add (or replace) the diagram block of handout H in place"""
    s = SCHEMAS.get(H['id'])
    if not s: return H
    H['intro'] = [b for b in H['intro'] if not b.get('schema')]
    H['intro'].insert(1, {'h': dict(LBL), 'html': s, 'schema': True})
    return H

if __name__ == '__main__':
    import sys
    print(SCHEMAS[sys.argv[1] if len(sys.argv) > 1 else 'acc_inf']['ru'])
