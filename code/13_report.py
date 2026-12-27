"""Scientific report for the pinned release. Narrative is specific to this analysis."""
from pathlib import Path
import csv,base64,html,json
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase.pdfmetrics import stringWidth
def read(n):return list(csv.DictReader(open('results/'+n+'.csv',encoding='utf8')))

E=html.escape
out=Path('report')
title='Geographic clustering, small-area risk and temporal stability of sudden infant mortality'
pdf=Canvas(str(out/'Study.pdf'),pagesize=(612,792),pageCompression=1,invariant=1)
pdf.setTitle(title)
pdf.setAuthor('Research Portfolio | Study 08 v1.0')
pdf.setSubject('Spatial epidemiology and Bayesian disease mapping in historical North Carolina')
navy='#162E42';deep='#006760';slate='#43596B';light='#E6F4F1';rule='#CAD8E0'
sections=['Summary','Design','Data history','Neighborhoods','Rates','Precision','Global tests','Local tests','Pooling','BYM2','Uncertainty','Diagnostics','Model checks','Time transfer','Benchmarks','Baseline shift','Sensitivity','Verification','Conclusions','Precision design','Precision results','References']
web=['''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'''+title+''' | Study 08 v1.0</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f6f7;font:112%/1.55 system-ui,sans-serif;color:#162e42;border-top:9px solid #006760}main,nav{max-width:56rem;margin:auto}
nav{padding:1.3rem;display:flex;flex-wrap:wrap;gap:.4rem 1.1rem}a,summary{color:#00615b;text-underline-offset:3px}a:focus-visible,summary:focus-visible,[tabindex]:focus-visible{outline:3px solid #9b440d;outline-offset:3px}
section{margin:0 auto 1.5rem;background:white;border-top:4px solid #006760;padding:clamp(1rem,5vw,3.1rem);overflow-wrap:anywhere}
h1,h2{font:700 clamp(1.8rem,5vw,2.5rem)/1.14 Georgia,serif;margin:.6rem 0 1rem}h1{font-size:clamp(2rem,6vw,3rem)}
h3,#p1 h2{color:#006760;font:700 1.27rem/1.3 system-ui;margin:1.4rem 0 .5rem}small{letter-spacing:.08em;color:#006760;font-weight:700}
.lead{color:#43596b;font-size:1.15rem}.note,figcaption{color:#43596b;font-size:.95rem}aside{padding:1.2rem;border-left:4px solid #006760;background:#e6f4f1;color:#00544f;font-weight:650}
figure{margin:1rem 0}img{display:block;width:100%;height:auto}details{margin:.75rem auto 1.4rem}summary{cursor:pointer;text-decoration:underline}
.scroll{overflow-x:auto;margin:.8rem 0}table{border-collapse:collapse;font-size:.91rem;width:100%;font-variant-numeric:tabular-nums}td,th{padding:.48rem .55rem;white-space:nowrap;text-align:right}
th:first-child{text-align:left}thead{color:#fff;background:#162e42}tbody tr:nth-child(even){background:#edf5f5}caption{text-align:left;font-weight:bold}#p22 div{margin:.65rem 0}
@media print{body,section{background:white;border:none}nav{display:none}section{break-before:page;margin:0;padding:0}figure,table{break-inside:avoid}#p1{break-before:auto}}
</style></head><body><nav aria-label="Study sections">''']
web+=['<a href="#p%d">%s</a>'%(i+1,v) for i,v in enumerate(sections)]+['</nav><main>']
num=0;L=44;W=524
def rect(x,y,w,h,col):
    pdf.setFillColor(HexColor(col));pdf.rect(x,y,w,h,fill=1,stroke=0)
def text(x,y,t,size=10,c=navy,font='Helvetica',align='left'):
    pdf.setFillColor(HexColor(c));pdf.setFont(font,size)
    (pdf.drawString if align=='left' else pdf.drawRightString)(x,y,t)
def done():
    print('Page',num,'bottom',round(y))
    assert y>=43,('overflow',num,y)
    web.append('</section>')
    rect(L,39,W,.65,rule)
    text(L,22,'STUDY 08      /      NORTH CAROLINA                            SPATIAL EPIDEMIOLOGY',8,slate,'Helvetica-Bold')
    text(L+W,22,f'{num:02d}    /    {len(sections)}',8.5,deep,'Helvetica-Bold','right')
    pdf.showPage()
def start(k,header,lead):
    global y,num
    if num:done()
    num+=1
    pdf.bookmarkPage(f'p{num}')
    pdf.addOutlineEntry(header,f'p{num}')
    rect(0,781,612,11,deep)
    text(L,746,'STUDY 08   /   V1.0      +      '+k.upper(),9,deep,'Helvetica-Bold')
    text(568,746,'NORTH CAROLINA    /    HISTORICAL',9,slate,'Helvetica-Bold','right')
    y=723
    h='h1' if num==1 else 'h2'
    web.append(f'<section id="p{num}"><small>08 · v1.0 &nbsp; / &nbsp; '+E(k.upper())+' &nbsp; • &nbsp; NORTH CAROLINA</small><'+h+'>'+E(header)+'</'+h+'>')
    para(header,27 if num>1 else 25.5,30 if num>1 else 32,navy,'Times-Bold',7)
    para(lead,12.4,16.5,slate,'Helvetica',13)
    web.append('<p class="lead">'+E(lead)+'</p>')
def para(t,size=11,leading=14.5,col=navy,font='Helvetica',gap=9,offset=0):
    global y
    p=Paragraph(E(t),ParagraphStyle('Normal',fontName=font,fontSize=size,leading=leading,textColor=HexColor(col)))
    hh=p.wrap(W-2*offset,780)[1]
    p.drawOn(pdf,L+offset,y-hh)
    y-=hh+gap
def p(t):
    para(t);web.append('<p>'+E(t)+'</p>')
def sub(t):
    global y
    y-=3;para(t,13.5,16,deep,'Helvetica-Bold',5)
    tag='h2' if num==1 else 'h3'
    web.append('<'+tag+'>'+E(t)+'</'+tag+'>')
def note(t):
    para(t,9.5,12.3,slate,'Helvetica',9);web.append('<p class="note">'+E(t)+'</p>')
def call(t):
    global y
    z=Paragraph(E(t),ParagraphStyle('callout',fontName='Helvetica-Bold',fontSize=11.5,leading=15,textColor=HexColor(deep)))
    h=z.wrap(W-28,750)[1]+21
    rect(L,y-h,W,h,light);rect(L,y-h,3,h,deep);z.drawOn(pdf,L+14,y-h+11)
    y-=h+13
    web.append('<aside>'+E(t)+'</aside>')
def table(headers,rows,widths,h=21,sz=9.6):
    global y
    assert sum(widths)==524
    web.append('<div class="scroll" role="region" aria-label="Results table" tabindex="0"><table><thead><tr>'+''.join('<th scope="col">'+E(v)+'</th>' for v in headers)+'</tr></thead><tbody>')
    for i,r in enumerate([headers]+rows):
        x=L;y-=h
        rect(x,y,W,h,navy if not i else ('#EFF5F6' if i%2==0 else '#F9FBFC'))
        for j,(v,width) in enumerate(zip(r,widths)):
            font='Helvetica-Bold' if i*j==0 else 'Helvetica'
            assert stringWidth(v,font,sz)<width-8,(num,v,width)
            text(x+6 if not j else x+width-6,y+(h-sz)/2+1.7,v,sz,'#FFFFFF' if not i else navy,font,'left' if not j else 'r')
            x+=width
        if i:web.append('<tr><th scope="row">'+E(r[0])+'</th>'+''.join('<td>'+E(v)+'</td>' for v in r[1:])+'</tr>')
    y-=10;web.append('</tbody></table></div>')
def fig(k,cap,w=W):
    global y
    path=Path('figures/'+k+'.png');im=Image.open(path);height=im.height*w/im.width
    pdf.drawImage(str(path),L+(W-w)/2,y-height,w,height)
    y-=height+3
    para(cap,9.4,12,slate,'Helvetica',11)
    web.append('<figure><img alt="'+E(alt[int(k[:2])-1])+'" src="data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode()+'"><figcaption>'+E(cap)+'</figcaption></figure>')

def ref(label,url):
    global y
    assert stringWidth(label,"Helvetica-Bold",10)<W,label
    text(L,y-10,label,10,deep,'Helvetica-Bold')
    pdf.linkURL(url,(L,y-14,L+W,y+2),relative=0,thickness=0)
    y-=17;web.append('<div><a href="'+E(url)+'">'+E(label)+'</a></div>')


alt=['Two county networks. Dare and Hyde are isolated in the seat network only.',
'Two county rate maps with a shared scale and a prominent early extreme in Anson.',
'Rates against births. The common-rate envelope widens toward smaller populations.',
'Pearson deviations around each period mean. The early pattern is stronger.',
'Rate estimates move away from observed extremes, especially in smaller counties.',
'The spatial model yields a smoother regional pattern than independent effects.',
'Interval widths and probabilities above the early reference vary across counties.',
'Observed rates show limited rank stability. Both signs occur in the log score comparison.',
'Spatial and independent models improve over statewide pooling in log score. Empirical Bayes is narrowly highest.',
'Bands contract in both early counties. The narrower Northampton band still includes 0.05.']
T=json.loads(Path('results/temporal.json').read_text())
perf={v['model']:v for v in read('performance')}
assert abs(T['mean']+.03468634393)<1.e-7 and len(perf)==17
def matrix(keys,cols,digits=3):
    def fmt(v):
        return '-infinity' if v=='-inf' else f'{float(v):.{digits}f}'
    return [[k]+[fmt(perf[k][j]) for j in cols.split()] for k in keys]
basic=['Pooled','Crude','Jeffreys','EB','IID','BYM2']
start('Research summary',title,'A retrospective study of 100 North Carolina counties across two historical observation windows, 1974–78 and 1979–84.')
call('Geographic clustering was detectable in both periods. Borrowing information from adjacent counties improved the description of early clustering but showed no clear advantage for estimating later mortality.')
sub('Question and design')
p('When births are few, a single death can move a county far up a rate ranking. We separated three questions. How much variation is compatible with unequal denominators? Is there residual geographic patterning? Does that pattern transfer to later counts?')
p('We compared a scaled spatial Poisson model (BYM2) with an independent county hierarchy (IID), using the same priors on the intercept and overall scale. Early deaths informed estimation. Later live births supplied the exposure for a single test of predictions in the same counties.')
sub('Results in brief')
table(['Measure','Early','Later'],[['Live births','329,962','422,392'],['Recorded deaths','667','836'],['Deaths per 1,000 births','2.021','1.979'],['Global Moran I on Pearson residuals','0.259','0.141'],['Adjusted upper-tail probability','0.00040','0.01495']],[288,118,118])
p('None of the 200 local tests passed the Holm threshold. County ranks correlated only modestly across time (Spearman 0.299). BYM2 scored 0.0347 natural log units lower per county than IID. A 95% geographic resampling band for the difference ran from -0.0826 to +0.0217. Empirical Bayes had the highest mean log score among the main comparisons.')
sub('Scope')
p('These results describe an aggregate historical record. They cannot establish causes, measure risk for a particular infant or support present-day clinical decisions.')
note('Study 08 v1.0  /  See pages 20–21 for the post-review precision analysis. The early Northampton Holm estimate was 0.05064 with a simultaneous Monte Carlo band spanning 0.05.')
start('01   /   Design','What should a good map predict?','A county surface can reproduce the geography of one period even when its details do not persist. We evaluated the two properties separately.')
sub('Descriptive target')
p('We estimated recorded sudden infant mortality per 1,000 live births. Within each period we compared raw rates and counts relative to the state reference. Joint simulations held the total number of deaths fixed and respected actual birth shares. These comparisons ask whether a common underlying rate could plausibly yield the spatial pattern.')
sub('Model-based target')
p('The early latent rate is an expected count per 1,000 births under a specified Poisson model. Independent county effects allow unexplained variation. Spatial structure lets some of that variation be shared preferentially across neighbors. The models have the same intercept and scale priors. Both use county history.')
sub('Predictive target')
p('For each county we averaged the Poisson probability of its realized later count across the early posterior, then took the natural logarithm. The main endpoint averages the BYM2 minus IID differences equally across counties. It scores marginal probabilities, without evaluating a single joint probability for the entire map. Higher scores favor the forecast assigning more mass to the outcome.')
call('This is a same-county transfer assessment conditional on realized later births. It does not test prediction in a new state, in areas with no history or under unknown exposure.')
sub('Protection against model selection')
p('The input audit preceded an internally time-stamped protocol. It compared the four source fields, and an initial six-row preview included later counts. Published work also described the later Anson result. Those values were not criteria for choosing models, tuning or exclusions. This retrospective exercise cannot claim complete blinding.')
p('After intake, the design table excluded later deaths. We fixed the comparisons, diagnostics, simulation counts and handling of influence before fitting. We hashed forecasts, chains and scoring code before computing later performance. No specification was selected on later scores.')
note('The plan and two hash records are in docs/Protocol.md and evidence. Local timestamps document the workflow. They are not third-party preregistration.')
start('02   /   Historical sources','From the original tables to 100 counties','The analysis uses one documented CRAN release. It does not merge conflicting variants of the historical example.')
sub('Historical endpoint')
p('Bivand traces the data to Symons, Grimson and Yuan, followed by the spatial analyses of Cressie and Read and Cressie and Chan [1–4]. The latter authors describe sudden unexpected infant death remaining unexplained after postmortem examination. We use the recorded SID category as supplied. Aggregate counts cannot confirm case investigation, exact age rules or uniform classification across counties and time.')
table(['Window','Start','End','Fields'],[['Early','1 July 1974','30 June 1978','BIR74 / SID74'],['Later','1 July 1979','30 June 1984','BIR79 / SID79']],[93,135,148,148])
p('The windows cover four and five years with a year between them [2]. Each denominator is live births over the corresponding window. These ratios compare accumulated deaths with accumulated births. They are neither annual death totals nor individual survival probabilities from a linked birth cohort.')
sub('Source authentication')
p('Downloads of spData 2.3.5 and spdep 1.4-3 matched the contemporaneous CRAN checksums. The acquisition record also pins both archives by SHA-256. We verified data representations within spData. They share provenance, so agreement cannot exclude errors inherited from common sources.')
p('The help entry describes a 21-column object and mentions a shapefile. The delivered R table has 15 columns. We joined it to the release GeoPackage using county IDs, verified names and checked all 400 analysis counts. Every expected North Carolina county FIPS occurred once. We found no missing counts or zero birth denominators.')
sub('Ethics and use')
p('A broad historical racial classification of births lacks corresponding mortality strata. We excluded it from analysis and display. Ecological correlations could misattribute structural conditions or differences in ascertainment to individuals. No group comparison is supported.')
note('spData declares CC0 [1,5]. We credit the authors and retain derived records and outlines. No spdep package text, code or original distribution archives are bundled. See docs/Sources.md.')
start('03   /   Spatial design','Where does a neighborhood end?','Published boundary lists, geometric contact and county-seat proximity encode different ideas of local information.')
fig('01_networks','Figure 1. Edges join projected centroids for display only. Orange rings mark Dare and Hyde, the two isolates in the historical county-seat graph. North is up in every map.')
table(['Graph','Links','Components','Degree','Changed pairs'],[['CR85 boundaries','246','1','1–9','0'],['CC89 seats','197','3','0–8','93'],['Queen contact','245','1','2–9','5'],['Rook line contact','231','1','2–9','19']],[157,70,100,75,122])
note('Changed pairs count the symmetric difference in unordered links relative to CR85. Components include singletons. Each R neighbor object matched its GAL file after ID conversion.')
sub('One primary graph and three alternatives')
p('We chose the connected Cressie–Read graph for historical comparability. Queen neighbors touch at a point or along an edge. Rook neighbors share a line. Both were constructed on the original polygons. The historical seat list uses a 30-mile convention. A fresh cutoff on supplied mile coordinates differed on two pairs, so we retained the published list.')
sub('Boundary checks')
p('The GeoPackage identifies NAD27 geographic coordinates (EPSG 4267). The original datum is an assumption in the historical account. All 100 multipart features were valid, with 108 component polygons and no overlapping interiors. We used a local NAD27 Albers equal-area projection for maps and geographic grouping. These generalized boundaries have no claim to current legal precision.')
start('04   /   Counts and rates','More deaths accompanied more births','The later window contained 169 additional deaths and 92,430 additional live births. The statewide rate was 2.09% lower.')
fig('02_observed','Figure 2. Common rate scale across windows. Unequal polygon sizes and birth counts make the darkest areas a poor guide to where most deaths occurred.')
sub('Observed and expected counts')
p('For county i with deaths Y and births B, its observed rate is 1,000 times Y / B. The state reference pools deaths and births before division. Multiplying county births by that state rate divided by 1,000 gives E. The standardized mortality ratio (SMR) is Y / E. An SMR of one denotes the period-specific state rate.')
call('Standardization here uses the statewide crude rate and birth exposure only. It provides no adjustment for age, infant characteristics, social context, coding practices or health care.')
table(['County, early window','Births','Deaths','Expected','Rate','SMR'],[['Tyrrell','248','0','0.50','0.00','0.00'],['Anson','1,570','15','3.17','9.55','4.73'],['Mecklenburg','21,588','44','43.64','2.04','1.01']],[152,77,71,87,71,66])
p('Thirteen counties recorded zero deaths in the early period and nine in the later period. Expected counts were below five in 56 and 49 counties respectively. These small expectations motivated simulation-based comparisons and partial pooling.')
note('Each county estimate, its exact Poisson limits and both reference denominators are in results/areas.csv.')
start('05   /   Sampling variability','A small denominator widens the range','At the early state rate, Tyrrell would expect about half a death. Zero observed deaths there leave substantial uncertainty.')
fig('03_precision','Figure 3. Shading gives pointwise central 95% Poisson count limits converted to rates at each birth count. Orange points lie outside. Discreteness creates the steps. These are descriptive limits without simultaneous error control.')
table(['Early birth range','Zeros','Rate SD','Noise SD','Mean width'],[['248–1,035','12','1.67','1.95','9.14'],['1,091–2,180','1','2.16','1.18','5.78'],['2,181–3,915','0','1.07','0.84','3.86'],['3,999–21,588','0','0.87','0.57','2.22']],[159,70,90,100,105])
note('Each row contains 25 counties. Noise SD is the square root of mean Poisson rate variance under the common state rate. Width averages two-sided exact 95% Poisson intervals for each observed county rate. Values use units per 1,000 births.')
p('The second group has more observed dispersion than the smallest group, partly reflecting Anson. A simple monotone story about denominator size misses this feature. Overall, the Pearson sum of squares divided by 99 was 2.28 early and 1.69 later. The common-rate Poisson benchmark leaves extra variation in both periods.')
p('For Tyrrell, the early 95% rate interval extends from zero to 14.87 per 1,000. Exact intervals for SMRs hold the internal reference fixed, so they omit its own uncertainty and dependence on each county.')
start('06   /   Spatial association','Clustering survived the exposure check','Global Moran I asks whether neighboring counties tend to deviate from the statewide reference in the same direction.')
sub('Reference distribution')
p('We calculated Pearson residuals (Y minus E) divided by the square root of E, then centered them across counties. For centered values z and row-normalized binary adjacency W, Moran I is the ratio of z-transpose W z to z-transpose z, multiplied by 100 divided by the sum of weights. Isolates have zero rows. Crude rates use the same centering.')
p('For each period we allocated its observed total across counties 19,999 times, with probabilities proportional to births. This is the conditional law under independent Poisson counts with a common rate. We recomputed the statistics on every draw. Inclusive upper-tail probabilities use one extra observation in numerator and denominator.')
table(['CR85 statistic','Early','Later'],[['Crude rate Moran I','0.2385','0.1549'],['Pearson Moran I','0.2587','0.1410'],['Null central 95% range','-0.132 to 0.122','-0.132 to 0.123'],['Simulated p','0.00020','0.01495'],['Approximate simulation SE','0.00010','0.00086'],['Holm p across periods','0.00040','0.01495'],['Independent overdispersion p','0.00015','0.01280']],[252,136,136])
sub('Allowing extra variation without neighbors')
p('A second simulation drew 19,999 sets of independent gamma–Poisson counts with dispersion fitted separately in each window and recomputed the baseline. Both observed statistics remained unusual. These plug-in probabilities condition on estimated dispersion. They probe one form of unstructured heterogeneity and are not exact tests against every possible independent model.')
call('The later statistic was smaller. We did not test equality between windows, and two values cannot establish a trend or persistence of any particular county cluster.')
start('07   /   Local association','No county passed the joint screening rule','A global pattern can coexist with considerable uncertainty about its specific locations.')
fig('04_residuals','Figure 4. Orange shows excess counts relative to each period baseline, scaled by the square root of expected deaths. Blue indicates deficits. These colors show signed deviations, without assigning local significance.')
sub('A family of 200 tests')
p('Following the local Moran decomposition [6], we multiplied each centered Pearson residual by the weighted mean of its neighbors and divided by the average squared centered residual. On CR85 the county mean equals global I. The atlas gives both signs separately. Matching signs indicate similarity. Opposing signs indicate local contrast.')
p('We doubled the smaller inclusive simulation tail and capped it at one. Holm correction covered 100 counties across both windows. The reference is the joint common-risk model. We did not treat each focal county value as fixed while permuting its neighbors.')
table(['Window','Nominal p up to .05','Smallest p','Smallest Holm p'],[['Early','11','0.0004','0.080'],['Later','8','0.0020','0.396']],[96,155,122,151])
p('The smallest early two-sided probability corresponds to only three simulated values in the smaller tail before the add-one correction. The minimum adjusted value is sensitive to Monte Carlo noise. We preserve this prespecified result. Pages 20–21 examine numerical precision separately. A lack of adjusted discoveries does not establish an absence of local structure.')
note('Model-based exceedance probabilities later in the report address a different question. They do not replace multiplicity-controlled local tests.')
start('08   /   Nonspatial estimation','What can pooling accomplish by itself?','The appropriate benchmark for geographic borrowing already allows heterogeneous county rates.')
fig('05_shrinkage','Figure 5. The dashed line represents no shrinkage. The horizontal line marks the early statewide rate. Symbol area increases with births. Both methods reduce the influence of the largest observed rates.')
sub('Empirical Bayes')
p('Let x be births in thousands and m the pooled training rate. With Gamma shape k and rate k / m, updating on Y events gives shape k + Y and rate k / m + x. We maximized the marginal count likelihood at k = 6.358 with m fixed. The posterior mean assigns the raw rate a weight of x divided by (x + k / m). Weights ranged from 7.3% to 87.3%.')
p('The corresponding negative binomial prediction includes uncertainty in the county rate conditional on these fitted hyperparameters. It omits uncertainty in the fitted population distribution. The independent Jeffreys comparison instead uses Gamma(Y + 0.5, x) without borrowing across counties.')
sub('Independent lognormal hierarchy')
p('The IID regression models log expected deaths as log x plus an intercept and a county effect. Effects are independent zero-mean normals given their shared standard deviation. The intercept has a zero-centered normal prior with SD 1.5. The exponential SD prior puts 5% probability above one log unit. The posterior mean SD was 0.407 with central 90% interval 0.310 to 0.511.')
start('09   /   Disease mapping','What neighboring counties contribute','BYM2 separates a common scale for latent heterogeneity from the degree of spatial organization [7,8].')
fig('06_surfaces','Figure 6. Early posterior means on a common scale. Both models condition on identical counts. Spatial borrowing allows otherwise similar county observations to yield different estimates in different neighborhoods.')
sub('A scaled spatial effect')
p('For adjacency A and degree matrix D, the intrinsic precision is D minus A. Invert on the sum-zero space within each connected component. Divide the covariance by the geometric mean of its diagonal to give the structured covariance K. Each isolated node has independent unit variance. The BYM2 covariance equals sigma squared times [(1 minus phi) I + phi K].')
p('We kept the IID intercept and SD priors and placed a uniform prior on phi. Eigendecomposition of K yields an exact Gaussian transform of independent standard normal draws. This integrates the two Gaussian components into their combined field without needing to identify both county effects separately.')
table(['Early parameter','Mean','Median','90% interval'],[['Log intercept','0.645','0.646','0.546 to 0.741'],['Overall SD, sigma','0.449','0.443','0.325 to 0.590'],['Spatial mixing, phi','0.700','0.737','0.297 to 0.974']],[182,85,85,172])
p('The mixing interval is broad. Phi refers to the scaled latent covariance. It cannot be read as the fraction of deaths caused by place or even as an identical fraction of variance in every county. Each county has its own diagonal element of K.')



start('10   /   Uncertainty','How precisely can risk be located?','Two counties with similar posterior means can support quite different conclusions about the size of the underlying rate.')
fig('07_uncertainty','Figure 7. Panel A shows the central 90% interval width for the early BYM2 rate. Panel B shows the probability of exceeding 2.021 per 1,000, conditional on the fitted model and a fixed empirical reference.')
table(['County','Observed','Mean','90% interval','Above state'],[['Tyrrell','0.00','2.42','0.94 to 4.63','57.2%'],['Anson','9.55','4.72','2.78 to 7.44','99.8%'],['Mecklenburg','2.04','1.93','1.51 to 2.40','35.5%']],[134,90,75,123,102])
sub('Three different readings of a map')
p('For Tyrrell, a zero among 248 births leaves substantial room for a positive latent rate. The model borrows strongly. In Mecklenburg, over 21,000 births constrain the estimate more tightly. Anson remains elevated after substantial shrinkage, with uncertainty extending well beyond the posterior mean.')
p('Eight counties had probabilities above 0.95 and eleven below 0.05 of exceeding the early state rate. These are descriptive posterior summaries using a threshold estimated from the same data. They involve no decision rule or simultaneous coverage guarantee.')
call('A credible interval describes uncertainty in an early latent rate. A predictive interval for a new count also includes Poisson variability. Neither automatically includes unmodeled change over time.')
start('11   /   Computation','Can the fitted distributions be trusted?','We checked the numerical calculation separately from whether a model describes or predicts the data well.')
sub('Sampling and parameterization')
p('A randomized trajectory Hamiltonian Monte Carlo sampler used log sigma, logit phi and a Gaussian basis for the latent field. The target includes both transformation Jacobians. A fixed diagonal speed matrix sets relative leapfrog scales. Step size adapts only during warmup. Every trajectory uses a Metropolis correction.')
p('Each specification has four independent chains, 1,250 warmup steps and 3,000 retained draws per chain. We checked finite differences at every chain start. The maximum scaled gradient discrepancy across accepted runs was below 0.00000003. Bulk and tail effective sample sizes (ESS) use split chains with rank transformations or quantile indicators [9].')
table(['Model','Max R-hat','Min bulk','Min tail','Min BFMI'],[['IID','1.0027','4,385','4,725','0.727'],['BYM2','1.0020','4,705','5,191','0.740'],['CC89','1.0022','4,600','4,828','0.708'],['Queen','1.0023','4,282','3,792','0.686'],['Rook','1.0026','4,606','3,818','0.702'],['All 13 final fits','1.0036','4,282','3,792','0.680']],[148,95,95,92,94])
note('R-hat takes the larger of rank-normalized and folded split values. Energy Bayesian fraction of missing information (BFMI) uses the squared successive energy changes relative to energy variance. ESS values are rounded.')
sub('One failed diagnostic and its resolution')
p('The initial BYM2 run omitting the smallest county had one retained divergence. This exceeded the prespecified tolerance. Before evaluation we saved the failed run and regenerated all four chains of that specification with fresh seeds and 63% of the adapted step size. No other fit required replacement.')
p('All 52 accepted chains passed the stated thresholds with zero retained divergences. The 156,000 retained joint draws support the reported computations. Good mixing does not eliminate misspecification or guarantee exact inference.')
start('12   /   Predictive checks','The spatial model captured early clustering','For each retained draw we simulated early deaths under that fitted county surface and recomputed a statewide reference.')
sub('Replication of early data')
p('Each summary below compares the actual statistic with 12,000 posterior predictive replicates. The check assesses the distribution of a full map, including noise. It uses early observations twice, for learning and for comparison. Tail fractions are descriptive measures of discrepancy.')
table(['Statistic','Observed','IID central 90%','BYM2 central 90%'],[['Zero counties','13','6 to 15','7 to 17'],['Pearson sum','225.57','150.20 to 293.40','154.54 to 297.48'],['Peak absolute residual','6.64','3.50 to 7.82','3.53 to 7.61'],['Moran I','0.259','-0.058 to 0.171','0.039 to 0.329']],[155,80,140,149])
p('Both hierarchies produced plausible numbers of zeros, overall deviations and extreme residuals. Their difference showed up in geographic ordering. Only 0.275% of IID replicate statistics reached the observed Moran I, compared with 19.45% under BYM2. The models share a count distribution and differ in how their county effects are allowed to covary.')
call('The IID model can learn some spatial pattern indirectly through observed county counts. Its replicate maps nevertheless resembled the observed spatial pattern less closely than BYM2 maps did.')
sub('Prior implications')
p('Sampling marginal rates before conditioning on deaths gave a median of about 0.99 per 1,000 and a central 95% range of 0.047 to 21.92 under BYM2. This is deliberately broad relative to these data. The lognormal Poisson construction gives a small amount of prior probability to impossible rates above 1,000 per 1,000, about 0.009% in the marginal simulation.')
p('Poisson variation is an approximation for rare counts. A more concentrated prior on overall SD and a separate change in spatial mixing assess sensitivity to regularization. The full prior summaries use sampled marginal values rather than moments that may be unstable in the tails.')
start('13   /   Temporal validation','Clustering did not guarantee transfer','County ranks were only modestly persistent. The Spearman correlation between early and later crude rates was 0.299.')
fig('08_transfer','Figure 8. Left, deaths per 1,000 with equality line. Right, paired score differences ordered from least to most favorable for BYM2. Each bar represents one county and preserves its sign.')
sub('Primary result')
p('The mean log predictive mass was -2.4502 for BYM2 and -2.4155 for IID. The difference was -0.0347 nats per county. BYM2 assigned more probability to the later count in 48 counties. The approximate Monte Carlo SE of the mean difference across independent chains was 0.0015. Numerical uncertainty is much smaller than geographic instability.')
p('We formed ten Ward groups from projected centroids before analysis, with 5 to 15 counties each. For each of 10,000 paired resamples we sampled ten groups with replacement and averaged the retained county differences, including repeated groups. The middle 95% ran from -0.0826 to +0.0217.')
call('The point estimate favors the independent hierarchy. Geographic reweighting allows either sign. These results give no clear evidence of a spatial predictive advantage or of equivalence.')
p('With each group omitted in turn, differences ranged from -0.0491 to -0.0177. Ten groups cannot capture the distribution of future periods. They need not be independent, and dependence can cross their boundaries. The resampling band describes conditional stability with forecasts fixed.')
start('14   /   Benchmarks','Partial pooling helped the count forecasts','The nonspatial empirical Bayes model had the highest main log score. Its small advantage over IID is descriptive.')
fig('09_models','Figure 9. A higher value favors the named model over IID. The crude forecast has negative infinite mean log score and cannot appear on this finite scale. Spatial alternatives are sensitivity analyses.')
table(['Forecast','Log score','MAE','RMSE','Bias','Birth MAE'],matrix(basic,'logscore mae rmse bias birth_mae'),[114,94,70,77,72,97])
note('Rates use deaths per 1,000 births. Absolute and squared errors compare the forecast mean with the observed later rate. Bias is forecast minus observed. Birth MAE weights by later births. Other columns weight counties equally.')
p('Direct transfer of raw rates assigned a zero event probability to nine counties that subsequently recorded deaths. We retained the resulting negative infinite log score. The independent Jeffreys update avoids impossible predictions but adds half an event to the rate numerator and yielded the largest positive bias.')
p('The pooled state forecast was competitive on absolute error. BYM2 improved its count log score while producing larger rate MAE. One criterion rewards a full predictive distribution and the other evaluates only the point estimate. The observed later rate itself contains sampling variation.')
start('15   /   Baseline and calibration','Did a changing state rate explain the result?','The shift from 2.021 to 1.979 per 1,000 births matters for absolute levels. We also assessed the allocation of a known total.')
sub('Absolute count forecasts')
table(['Forecast','Total mean','90% covered','Mean width','Allocation MAE','Gain / death'],[[k,f"{float(perf[k]['predicted_deaths']):.1f}",f"{float(perf[k]['coverage']):.0%}",f"{float(perf[k]['width']):.2f}",f"{float(perf[k]['conditional_mae']):.3f}",'-infinity' if k=='Crude' else f"{float(perf[k]['allocation_per_death']):.4f}"] for k in basic],[97,76,86,80,98,87],21,9.1)
note('Coverage is the fraction of 100 later counts inside inclusive central 90% predictive limits. Width is upper count minus lower count. Allocation columns use the observed later total and are retrospective.')
p('Using the early state rate at the later birth volume predicted 853.8 deaths against 836 recorded. BYM2 and IID both predicted about 846. Discrete intervals can exceed nominal coverage. These marginal frequencies from one map do not establish long-run calibration or simultaneous coverage.')
sub('A retrospective allocation check')
p('We normalized each fixed vector of predicted mean counts to sum to one. Multiplying those shares by 836 removes level error. Allocation MAE uses those rescaled counts per 1,000 births. The log gain averages log predicted share relative to the birth share, weighted by each county’s fraction of observed deaths.')
p('Both BYM2 and IID had negative log gain relative to allocating the known total by births. BYM2 also had larger rescaled MAE than IID. Removing a common level shift did not reverse the main ordering. This is a score for fixed shares, distinct from integrating the predictive distribution of counts.')
call('The later statewide total is known only after observation. It was excluded from model fitting and from every absolute forecast. The allocation check cannot be deployed prospectively.')
start('16   /   Robustness','Graph, prior and influence checks','All prespecified spatial alternatives had lower mean log scores than the primary independent benchmark. Their differences are small.')
table(['Model','Mean phi','Early I','Later I','Log score','MAE'],[['CR85','0.700','0.259','0.141','-2.4502','0.931'],['Queen','0.694','0.253','0.139','-2.4492','0.931'],['Rook','0.749','0.282','0.158','-2.4477','0.932'],['County seats','0.689','0.338','0.168','-2.4363','0.915'],['Tighter SD','0.680','0.259','0.141','-2.4462','0.928'],['Lower mixing','0.548','0.259','0.141','-2.4514','0.929']],[117,78,75,75,96,83])
note('I denotes observed Pearson Moran I on the stated graph. Prior variants retain CR85. The county-seat model had birth-weighted MAE 0.648, slightly lower than IID at 0.652.')
p('We halved the SD prior’s 95th percentile to 0.5, then separately replaced uniform mixing with Beta(1,2). The latter reduced posterior mean phi to 0.548, showing appreciable prior sensitivity despite little change in temporal scores. These variants were retained without selection.')
sub('Removing one early likelihood contribution')
table(['Omitted county','Reason','All 100','Other 99','Original 99'],[['Mecklenburg','Most births','-0.0385','-0.0458','-0.0411'],['Tyrrell','Fewest births','-0.0373','-0.0359','-0.0338'],['Anson','Largest residual','-0.0580','-0.0582','-0.0409']],[125,127,82,90,100])
note('Entries are BYM2 minus IID log scores. Other 99 uses the refits and excludes the focal county from evaluation. Original 99 removes that score without refitting. All graph nodes remain.')
p('Anson recorded 15 deaths among 1,570 early births and four among 1,875 later births. Its influence is visible, but the negative contrast does not depend on that one observation. Across all single-county score deletions without refitting, the contrast ranged from -0.0434 to -0.0277.')
p('The county omissions are targeted stress tests. The full evaluation still uses historical counties. Three omissions do not establish prediction quality for an entirely unobserved region.')

start('17   /   Verification','Two computational routes to the answer','Independent calculations address errors in extraction, numerical integration and scoring. The same historical data underlie every route.')
sub('Reconstruction in R')
p('A separate R implementation matched counties to the R table by name. It reconstructed both historical adjacency matrices, compared the scaled variances using an ordinary constrained matrix inverse, and recalculated observed rates, expected counts, SMRs, Pearson residuals, Moran statistics and Holm corrections.')
p('For Bayesian forecasts it read retained log rates and evaluated the Poisson masses again. For each central limit it checked that the mixture distribution crossed the target probability at the stated count. It fitted the empirical Bayes shape using an independent optimizer. All 17 forecast rows and their summary metrics were checked, including the infinite crude-score penalty.')
table(['Check','Result'],[['R numeric comparisons','34,287 in 86 groups'],['Largest absolute discrepancy','0.000000177'],['Paired log score difference in R','-0.03468634'],['Maximum integration refinement change','Below 0.000000002'],['Largest relative IID mean discrepancy','0.693%']],[294,230])
sub('A sampler-independent IID calculation')
p('For each intercept and SD on a grid, we located each county’s conditional log-rate mode and scaled by local curvature. Adaptive Gauss–Hermite quadrature integrated the conditional likelihood and first rate moment. We then integrated the two shared parameters. Increasing from 16 to 30 nodes and halving grid spacing gave stable means.')
p('The refined SD mean was 0.40680 compared with 0.40729 from sampling. This check covers the two shared parameters and all 100 IID means. It does not independently integrate the spatial posterior. R uses the same saved spatial draws for forecast reconstruction.')
note('This is computational cross-checking within the project. It provides neither external validation nor an independent scientific peer review. The companion verification files give tolerances and individual differences.')
start('18   /   Interpretation','What persists across these two windows?','The evidence supports clustering as a feature of the maps. Persistence of the individual county pattern is much less certain.')
sub('Population size explains part of the contrast')
p('The smallest counties supplied nearly all early zero counts. Count discreteness and unequal precision make raw rankings unreliable. Yet the observed neighboring deviations were larger than expected in simulations that retained unequal denominators, even with one fitted form of extra independent variation.')
sub('Spatial organization and prediction are separate')
p('The fitted spatial process reproduced early spatial association more convincingly than independent effects. A later period can show clustering in different places or at a different strength. Carrying its predecessor’s surface forward can then transfer early noise or obsolete regional differences. The observed score comparison is consistent with several such mechanisms and does not identify one.')
sub('Limits on inference')
p('Only two aggregate windows are available. Later births are treated as known. The forecasts assume a persistent latent county rate with fresh count variation, without a separately estimated temporal process. County boundaries, ascertainment, denominator composition and changes within each window could affect the result. We have no annual replication and no new geographic population.')
p('The graph is a modeling choice. Historical residence, care patterns and other unobserved factors need not follow county adjacency. Local tests use a joint homogeneous reference and have limited tail resolution. No demographic or clinical mechanism is inferred from the maps.')
call('For this historical comparison, nonspatial pooling remains a credible benchmark. A map that better represents early spatial structure did not deliver a clear later predictive gain.')
sub('Research responsibility')
p('The portfolio owner directs the work and retains responsibility for interpretation and release. Codex assisted with source research, implementation, computation, checking and writing. The post-review calculation on pages 20–21 addresses simulation precision alone.')
# Post-review section only. The preceding results remain the prespecified analysis.
prec={(a['period'],a['name']):a for a in read('precision')}
assert len(prec)==200 and all(float(v['new_holm'])>.05 for v in prec.values())
A,B=[prec['1974-78',name] for name in ('Northampton','Robeson')]
assert int(A['new_upper_hits'])==1265 and int(B['new_upper_hits'])==1881
start('Supplement   /   Post-review design','How precise were the local tests?','Independent review identified sensitivity to the number of simulated maps. We fixed a separate higher-precision calculation before running it.')
sub('Why reconsider precision?')
p('In the original analysis, only three of 19,999 simulated maps had an upper-tail value at least as extreme as the observed statistic for each of two early counties. Northampton and Robeson therefore tied at p = 0.0004 and Holm p = 0.080. A single hit at first rank changes the uncapped adjusted estimate by 0.020 when the rank remains fixed.')
p('An independent reviewer reported an early estimate near 0.051 for Northampton using two million maps. We did not pool those counts with ours. The follow-up was motivated by that review. It is supplementary and leaves the original outcomes on page 8 intact.')
sub('Fixed computation')
p('The supplementary plan fixed 10,000,000 maps in each period. Independent PCG64 child streams used entropy 812025073 and spawn keys 0 and 1. We completed 1,000 consecutive batches of 10,000 per period. We neither stopped early nor extended the runs after seeing the estimates.')
p('Each map kept the observed total of 667 or 836 deaths, allocating them with the period’s birth shares. We retained CR85 neighbors, centered Pearson residuals, local Moran I and both inclusive tails with the original numerical tolerance. The smaller tail count plus one was doubled and divided by 10,000,001, capped at one. Holm adjustment again covered all 200 county-period tests.')
sub('Accounting for uncertain ranks')
p('Exact binomial limits on hit counts quantify simulation error [10]. For pointwise two-sided bounds, we allowed 0.025 error per direction. For simultaneous bounds, we allowed 0.05 divided by 400 per direction. We doubled the smaller endpoint at each side and capped at one. Applying Holm separately to the lower and upper vectors lets ranks change [11].')
call('The simultaneous bands cover numerical uncertainty for a fixed observed map and null model. They do not quantify uncertainty about latent mortality or the consequences of changing the model.')
note('The original directional counts were recovered by replaying the original streams only. All 200 original local p values and their Holm adjustments matched within numerical tolerance. See docs/Precision-plan.md and results/precision.csv.')
start('Supplement   /   Post-review results','Northampton remained close to 0.05','The more precise estimate for early Northampton was 0.05064. Its simultaneous simulation band crosses 0.05. The band for early Robeson lies entirely above 0.05.')
fig('10_precision','Figure 10. Early local tests. Dots give Holm estimates. Bars show conservative 95% simultaneous Monte Carlo bounds over 200 tests, separately for each run size. The dashed line is 0.05. Panel B uses a narrower scale.')
def prec_row(row,k):
    return [f"{int(row[k+'_upper_hits']):,}",f"{float(row[k+'_p']):.7f}",f"{float(row[k+'_holm']):.5f}"]
table(['Early county','Old hits','Old p','Old Holm','New hits','New p','New Holm'],[[q['name']]+prec_row(q,'original')+prec_row(q,'new') for q in [A,B]],[106,54,76,67,67,80,74],21,9.2)
note('Hits are inclusive upper-tail counts, the smaller tail for both counties. The original and new denominators are 19,999 and 10,000,000 maps respectively. The p columns are two-sided with the add-one correction.')
table(['Early county','Original Holm band','New Holm band','New raw p interval'],[['Northampton','0.00147 to 0.32955','0.04532 to 0.05628','0.0002373 to 0.0002694'],['Robeson','0.00147 to 0.32955','0.06842 to 0.08171','0.0003570 to 0.0003961']],[102,135,128,159],21,9.2)
p('The original tie separated. Early Northampton ranked first and Robeson second. In the later window the smallest new Holm value was 0.34998 for Robeson. No adjusted point estimate met the 0.05 rule in either run. Northampton was the only test whose new simultaneous band included the threshold.')
p('R independently reconstructed observed statistics and reduced the saved tail counts. It verified the two-sided and Holm calculations and the interval endpoints across 5,400 comparisons. This checks computation using the same simulated counts.')
call('The exact side of the threshold remains unresolved for Northampton. The original clustering findings and the absence of a clear spatial forecasting advantage are unchanged.')


start('References   /   Reading guide','Sources and supporting materials','The numbered references link to data records, original scholarship and computational methods. The project uses aggregate historical data only.')
sub('Records and original research')
ref('[1] Bivand, Nowosad, Lovelace et al.  spData, CRAN package record','https://CRAN.R-project.org/package=spData')
ref('[1] North Carolina SIDS data.  nc.sids source bibliography and field definitions','https://search.r-project.org/CRAN/refmans/spData/html/nc.sids.html')
ref('[2] Bivand.  Introduction to the North Carolina SIDS data set, spdep vignette','https://r-spatial.github.io/spdep/articles/sids.html')
ref('[3] Cressie & Chan.  Spatial Modeling of Regional Variables, Census research report','https://www.census.gov/content/dam/Census/library/working-papers/1986/adrm/rr86-26.pdf')
ref('[4] Cressie & Chan (1989).  Spatial Modeling of Regional Variables, JASA 84, 393–401','https://doi.org/10.1080/01621459.1989.10478783')
ref('[5] Creative Commons.  CC0 1.0 Universal','https://creativecommons.org/publicdomain/zero/1.0/')
p('The source trail also includes Symons, Grimson & Yuan (1983), Clustering of Rare Events, Cressie & Read (1985), Do Sudden Infant Deaths Come in Clusters?, and Cressie (1991), Statistics for Spatial Data, pp. 386–389. We used the package citations and historical accounts for this lineage.')
sub('Statistical methods')
ref('[6] Anselin (1995).  Local indicators of spatial association','https://doi.org/10.1111/j.1538-4632.1995.tb00338.x')
ref('[7] Riebler et al. (2016).  A scaled Bayesian spatial model for disease mapping','https://arxiv.org/abs/1601.01180')
ref('[8] Freni-Sterrantino, Ventrucci & Rue (2018).  Disconnected intrinsic models','https://pubmed.ncbi.nlm.nih.gov/30390932/')
ref('[9] Vehtari et al.  Rank normalization, folding and localization, technical appendix','https://avehtari.github.io/rhat_ess/rhat_ess.html')
ref('[10] R statistical documentation.  Exact binomial confidence limits','https://stat.ethz.ch/R-manual/R-devel/library/stats/help/binom.test.html')
ref('[11] R statistical documentation.  Multiple comparisons and the Holm method','https://stat.ethz.ch/R-manual/R-devel/library/stats/html/p.adjust.html')
ref('Further reading.  Marshall (1991), empirical Bayes estimators for mortality maps','https://ideas.repec.org/a/bla/jorssc/v40y1991i2p283-294.html')
sub('Inside the distribution')
p('Open atlas/index.html for the offline county explorer. The project README links the protocol, source record and reproduction instructions. The results directory holds rates, edges, posterior summaries, temporal scores and uncertainty checks. The review companion retains the chain evidence. See docs/Precision.md for the complete supplementary method.')
note('All maps use the historic spData county geometry transformed to NAD27 Albers. Geographic graphics and calculations were created for this study. The design section explains prior exposure to a preview of later outcomes. All computed performance comparisons followed the forecast lock.')
done()
assert num==len(sections)
pdf.save()
web.append('</main></body></html>')
(out/'Study.html').write_text(''.join(web),encoding='utf8')


