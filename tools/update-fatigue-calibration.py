from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import re, math, json, csv, argparse

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / 'dist'
OUT = D / 'images/composite'
FONT = Path(r'C:\Windows\Fonts')
parser = argparse.ArgumentParser(description='Generate non-dimensional trend figures from a private calibration comparison CSV. No raw pressure or life data is published.')
parser.add_argument('--comparison-csv', required=True, type=Path)
args = parser.parse_args()
with args.comparison_csv.open(encoding='utf-8-sig', newline='') as f:
    comparison = list(csv.DictReader(f))
model = sorted((float(r['autofrettage_bar']), float(r['revised_cycles'])) for r in comparison)
measured = sorted((float(r['autofrettage_bar']), float(r['actual_review'])) for r in comparison if r['actual_review'].strip())
assert len(measured) == 18 and len(model) >= 18
assert all(math.isfinite(p) and math.isfinite(n) and n > 0 for p,n in model+measured)

DATA = {
'ko': {
'head':'Type III 복합재 용기 · 자긴압력별 반복수명 연구',
'sub':'실제 반복시험 18개 자료점과 구조해석 결과의 재보정 비교',
'section':'01 | 용기 축방향 단면 (개념도)',
'center':'내부 공간',
'residual':'라이너와 복합재의 하중분담 및 잔류응력',
'liner':'금속 라이너','composite':'복합재',
'chart':'02 | 반복시험과 해석 예측의 경향 (상대 척도)',
'legend1':'실측 자료점','legend2':'보정 모델','ylabel':'반복수명','xlabel':'자긴압력 (상대 변화)',
'metrics':['평균 절대 백분율 오차 (MAPE)','한 점 제외 교차검증 (LOO)'],
'result':'03 | 보정 결과와 적용 범위',
'lines':['18개 용기 실제 압력 반복시험수행', '자긴압력에 따라 실제와 해석 반복수명 결과 도출', '신뢰성 있는 이론 및 예측 기법 축적'],
'foot':'자료점별 편차가 있으며, 최종 제품 성능은 해당 제품 실물 시험 및 인증 절차로 확인합니다.',
'heading':'자긴압력별 용기 반복 압력 수명예측 : 실제 반복데이터 비교분석',
'caption':'실측 18개 자료점의 사후 재보정 결과: 실측 보정 평균오차(MAPE) 10.98%, 한 점 제외 교차검증 평균오차(LOO) 12.95%. 상대 척도로 표시한 비교이며 실제 압력·수명 수치는 공개하지 않습니다.',
'mape_label':'실측 보정 평균오차 (MAPE)','loo_label':'한 점 제외 교차검증 평균오차 (LOO)',
'alt':'Type III 용기 단면 개념도 및 18개 실측 자료점의 재보정 오차 비교'},
'en': {
'head':'Type III composite vessels · cyclic fatigue study',
'sub':'Retrospective recalibration of structural analysis against 18 cyclic-test data points',
'section':'01 | Axial vessel section (schematic)',
'center':'Internal volume',
'residual':'Load sharing and residual stress in liner and composite',
'liner':'Metal liner','composite':'Composite',
'chart':'02 | Measured vs predicted cyclic life (relative scale)',
'legend1':'Measured data','legend2':'Recalibrated model','ylabel':'Cyclic life','xlabel':'Autofrettage pressure (relative change)',
'metrics':['Mean absolute percentage error (MAPE)','Leave-one-out cross-validation (LOO)'],
'result':'03 | Model scope and results',
'lines':['Actual pressure cycling tests on 18 vessels', 'Measured and predicted lives by autofrettage pressure', 'Building reliable theoretical and predictive methods'],
'foot':'Individual deviations remain; final vessel performance must be confirmed by product-specific physical tests and certification.',
'heading':'Cyclic-pressure life prediction by autofrettage pressure: comparison with actual test data',
'caption':'Retrospective recalibration against 18 measured test points: mean absolute percentage error of fit (MAPE) 10.98%, mean leave-one-out cross-validation error (LOO) 12.95%. The trend is shown on relative scales without disclosing pressure or cycle-count values.',
'mape_label':'Mean fitting error (MAPE)','loo_label':'Mean leave-one-out CV error (LOO)',
'alt':'Type III vessel schematic and error metrics for retrospective calibration against 18 actual cyclic-test points'},
'pl': {
'head':'Zbiorniki kompozytowe typu III · badanie trwałości',
'sub':'Ponowna kalibracja analizy konstrukcji na podstawie 18 rzeczywistych punktów pomiarowych',
'section':'01 | Przekrój osiowy zbiornika (schemat)',
'center':'Przestrzeń wewnętrzna',
'residual':'Podział obciążeń i naprężenia własne linera oraz kompozytu',
'liner':'Liner metalowy','composite':'Kompozyt',
'chart':'02 | Próby a prognoza trwałości (skala względna)',
'legend1':'Punkty pomiarowe','legend2':'Model po kalibracji','ylabel':'Trwałość','xlabel':'Ciśnienie autofretażu (zmiana względna)',
'metrics':['Średni bezwzględny błąd procentowy (MAPE)','Walidacja z pominięciem jednej próby (LOO)'],
'result':'03 | Wyniki i zakres modelu',
'lines':['Rzeczywiste próby cykliczne 18 zbiorników', 'Trwałość zmierzona i obliczona wg ciśnienia autofretażu', 'Rozwój wiarygodnych metod teoretycznych i prognoz'],
'foot':'Występują odchylenia poszczególnych wyników; ostateczne właściwości wymagają badań i certyfikacji konkretnego wyrobu.',
'heading':'Prognoza trwałości zmęczeniowej zależnie od ciśnienia autofretażu: porównanie z rzeczywistymi próbami',
'caption':'Ponowna kalibracja retrospektywna na podstawie 18 punktów pomiarowych: średni bezwzględny błąd procentowy dopasowania (MAPE) 10,98%, średni błąd walidacji z pominięciem jednej próby (LOO) 12,95%. Wykres przedstawia skalę względną bez ujawniania wartości ciśnienia i liczby cykli.',
'mape_label':'Średni błąd dopasowania (MAPE)','loo_label':'Średni błąd walidacji krzyżowej (LOO)',
'alt':'Schemat przekroju zbiornika typu III i wskaźniki błędów ponownej kalibracji na 18 punktach rzeczywistych prób'},
'ja': {
'head':'Type III 複合材容器・自緊圧力別の繰返し寿命研究',
'sub':'実際の繰返し試験18データ点と構造解析結果による再校正の比較',
'section':'01 | 容器の軸方向断面（概念図）',
'center':'内部空間',
'residual':'ライナーと複合材の荷重分担および残留応力',
'liner':'金属ライナー','composite':'複合材',
'chart':'02 | 繰返し試験と解析予測の傾向（相対尺度）',
'legend1':'実測データ点','legend2':'再校正モデル','ylabel':'繰返し寿命','xlabel':'自緊圧力（相対変化）',
'metrics':['平均絶対パーセント誤差（MAPE）','1点除外交差検証（LOO）'],
'result':'03 | 校正結果と適用範囲',
'lines':['18本の容器で実際の繰返し加圧試験を実施', '自緊圧力別に実測・解析の繰返し寿命を算出', '信頼性のある理論と予測技術を蓄積'],
'foot':'個々の誤差は残るため、最終性能は対象製品の実物試験と認証手順によって確認する必要があります。',
'heading':'自緊圧力別の容器繰返し圧力寿命予測：実際の繰返し試験データとの比較分析',
'caption':'実測18データ点による事後再校正の結果：実測校正の平均誤差（MAPE）10.98%、1点除外交差検証の平均誤差（LOO）12.95%。 相対尺度で表示し、実際の圧力・寿命の数値は公開していません。',
'mape_label':'実測校正の平均誤差（MAPE）','loo_label':'1点除外交差検証の平均誤差（LOO）',
'alt':'Type III容器断面の概念図と実測18データ点に基づく再校正の誤差指標'}
}
W,H=1600,940
ink='#1d3931'; orange='#e17b49'; pale='#f3f3ee'; steel='#9eb3bd'; teal='#2c7881'
def image(locale, a):
    fpaths={'ko':('malgun.ttf','malgunbd.ttf'),'ja':('YuGothM.ttc','YuGothB.ttc'),'en':('arial.ttf','arialbd.ttf'),'pl':('arial.ttf','arialbd.ttf')}
    regular,bold=fpaths[locale]
    def font(size,strong=False): return ImageFont.truetype(str(FONT/(bold if strong else regular)),size)
    im=Image.new('RGB',(W,H),pale); d=ImageDraw.Draw(im)
    def txt(x,y,s,size=24,c=ink,strong=False,anchor='la',maxw=None):
        while maxw and d.textlength(s,font=font(size,strong))>maxw and size>15:size-=1
        d.text((x,y),s,font=font(size,strong),fill=c,anchor=anchor)
    d.rectangle((0,0,W,10),fill=orange)
    txt(60,40,'TESFAC | COMPOSITE VESSEL ENGINEERING',26,'#ac592e',True)
    txt(60,78,a['head'],46,maxw=1480,strong=True)
    txt(60,140,a['sub'],25,c='#51675e',maxw=1480)
    d.rounded_rectangle((60,187,1540,500),16,fill='#ffffff',outline='#d2dfd8',width=2)
    txt(94,207,a['section'],27,strong=True)
    # Original, deliberately non-dimensional schematic: smooth conceptual liner and composite shell.
    # The detailed model and manufacturing geometry are not represented by this public illustration.
    # Bezier-based outline with one central cavity, one neck on each side, and nested material layers.
    def bez(a,b,c,e,n=24):
        return [((1-t)**3*a[0]+3*(1-t)**2*t*b[0]+3*(1-t)*t*t*c[0]+t**3*e[0],(1-t)**3*a[1]+3*(1-t)**2*t*b[1]+3*(1-t)*t*t*c[1]+t**3*e[1]) for t in [j/n for j in range(n+1)]]
    def shape(delta):
        x0=450+delta;x1=1150-delta; ytop=256+delta; ybot=458-delta;ycent=357;n=23-delta*.12
        upper=[(x0,ycent-n)] + bez((x0,ycent-n),(x0+45,ycent-n),(x0+36,ytop),(x0+112,ytop)) + [(x1-112,ytop)] + bez((x1-112,ytop),(x1-36,ytop),(x1-45,ycent-n),(x1,ycent-n))
        return upper+[(x1,ycent+n)]+[(xx,2*ycent-yy) for xx,yy in reversed(upper)]
    for delta,col in [(0,orange),(3,teal),(7,'#3c8e6d'),(11,steel),(20,'#eaf1f3')]: d.polygon(shape(delta),fill=col)
    for x in range(430,1170,26): d.line((x,357,x+13,357),fill='#91a9b5',width=2)
    txt(800,335,a['center'],25,c='#425b68',strong=True,anchor='mm')
    txt(800,385,a['residual'],22,c='#425b68',anchor='mm',maxw=610)
    d.rectangle((94,468,110,484),fill=steel);txt(120,464,a['liner'],20)
    d.rectangle((280,468,296,484),fill=teal);txt(306,464,a['composite'],20)
    d.rounded_rectangle((60,520,995,870),16,fill='white',outline='#d2dfd8',width=2)
    txt(94,542,a['chart'],27,strong=True)
    # Actual measured points and the recalibrated model curve. Relative scaling is used only for display.
    # Exact pressure and life data is never serialized into the public site.
    px0,px1,py0,py1=205,955,625,809
    pmin=min(p for p,n in model); pmax=max(p for p,n in model)
    nmax=max(n for p,n in model+measured)
    xp=lambda p:px0+(px1-px0)*(p-pmin)/(pmax-pmin)
    yp=lambda n:py1-(py1-py0)*n/nmax
    for yy in (py0,(py0+py1)/2,py1):
        d.line((px0,yy,px1,yy),fill='#e7eeeb',width=2)
    d.line((px0,py0,px0,py1),fill='#738b82',width=2)
    d.line((px0,py1,px1,py1),fill='#738b82',width=2)
    txt(94,625,a['ylabel'],19,c='#51675e',maxw=104)
    d.ellipse((220,590,232,602),fill=orange,outline='#b8643d',width=1)
    txt(241,587,a['legend1'],20,c=ink,maxw=275)
    d.line((535,596,583,596),fill=teal,width=4)
    txt(593,587,a['legend2'],20,c=ink,maxw=335)
    d.line([(xp(p),yp(n)) for p,n in model],fill=teal,width=5,joint='curve')
    for pressure,life in measured:
        x,y=xp(pressure),yp(life)
        d.ellipse((x-6,y-6,x+6,y+6),fill=orange,outline='white',width=2)
    txt((px0+px1)/2,832,a['xlabel'],20,c='#51675e',anchor='ma',maxw=850)
    d.rounded_rectangle((1015,520,1540,870),16,fill=ink)
    txt(1048,542,a['result'],27,c='#d5e4db',strong=True,maxw=459)
    m='10,98%' if locale=='pl' else '10.98%'
    txt(1048,597,m,67,c='#ffb681',strong=True,maxw=457)
    txt(1048,671,a['mape_label'],23,c='white',strong=True,maxw=455)
    txt(1048,705,a['loo_label']+' '+('12,95%' if locale=='pl' else '12.95%'),23,c='white',strong=True,maxw=455)
    d.line((1049,736,1505,736),fill='#48695b',width=2)
    for i,line in enumerate(a['lines']):
        txt(1048,743+i*37,line,20,c='white',maxw=458)
    txt(60,903,a['foot'],21,c='#51675e',maxw=1480)
    im.save(OUT/f'fatigue_life_{locale}.png',optimize=True)
for loc,a in DATA.items():
    image(loc,a)
    suffix='' if loc=='ko' else '-'+loc
    for stem in ('composite','composite-analysis'):
        fp=D/f'{stem}{suffix}.html'
        s=fp.read_text(encoding='utf-8')
        token=f'images/composite/fatigue_life_{loc}.png'
        # Only the targeted figure is revised; all other visuals and text stay intact.
        pattern=r'(<figure class="cv-photo-frame"><h3>)[^<]*(</h3><div class="cv-analysis-media"><a href=")'+re.escape(token)+r'(?:\?[^"]*)?(" target="_blank" rel="noopener"><img src=")'+re.escape(token)+r'(?:\?[^"]*)?(" alt=")[^"]*("></a></div><figcaption>)[^<]*(</figcaption></figure>)'
        def sub(m):return m[1]+a['heading']+m[2]+token+'?v=20261226-calibration5'+m[3]+token+'?v=20261226-calibration5'+m[4]+a['alt']+m[5]+a['caption']+m[6]
        new,n=re.subn(pattern,sub,s)
        assert n==1, str(fp)+': '+str(n)
        fp.write_text(new,encoding='utf-8',newline='')
print('Updated four translated data graphics and eight localized HTML pages.')
