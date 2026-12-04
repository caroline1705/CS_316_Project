'use strict';
class APIError extends Error {
 constructor(message, errors=[]) { super(message); this.errors=errors; }
}
async function requestAPI(path, {query, body, signal}={}) {
 const url=new URL(path,window.location.origin);
 if(query) for(const [key,value] of Object.entries(query)) if(value!==undefined&&value!==null) url.searchParams.set(key,value);
 const timeout=new AbortController();
 const timer=setTimeout(()=>timeout.abort(),30000);
 const abort=()=>timeout.abort();
 if(signal) { if(signal.aborted) abort(); else signal.addEventListener('abort',abort,{once:true}); }
 try {
  const response=await fetch(url,{method:body===undefined?'GET':'POST',headers:body===undefined?{Accept:'application/json'}:{Accept:'application/json','Content-Type':'application/json'},body:body===undefined?undefined:JSON.stringify(body),signal:timeout.signal,cache:'no-store'});
  let data;
  try { data=await response.json(); } catch { throw new APIError('The server returned an unreadable response. Restart the prototype server and try again.'); }
  if(!response.ok) throw new APIError(data.error||data.errors?.join(' ')||`Request failed (${response.status}).`,data.errors||[]);
  return data;
 } catch(error) {
  if(error instanceof APIError) throw error;
  if(error.name==='AbortError') throw new APIError('The request was interrupted or timed out. Please try again.');
  throw new APIError('Cannot reach the backend. Start the prototype server and try again.');
 } finally {
  clearTimeout(timer);if(signal)signal.removeEventListener('abort',abort);
 }
}

const $=id=>document.getElementById(id);
const esc=s=>String(s??'—').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const money=n=>new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:2}).format(n);
const option=(value,label)=>`<option value="${esc(value)}">${esc(label)}</option>`;
const placeholder=()=>option('','Please Select');
let page=1;
const PAGE_SIZE=1;

const link=(url,label)=>/^https?:\/\//i.test(url||'')?`<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(label)}</a>`:'No link recorded';
const fields=['cancer','regimen','subtype','age','size','address','state','county','income','otherIncome','expenses','infants','toddlers','preschoolers','schoolAge','missedHours','hourly','insurance','deductible','coinsurance','cap'];
const numeric=['age','size','income','otherIncome','expenses','infants','toddlers','preschoolers','schoolAge','missedHours','hourly','deductible','coinsurance','cap'];
const AGE_LABELS={INFANT:'Infant',TODDLER:'Toddler',PRESCHOOL:'Preschool',SCHOOL_AGE:'School age'};
const CASES=[
 {cancer:'BREAST',age:42,size:3,location:'durham_demo',income:54000,otherIncome:6000,expenses:3000,infants:0,toddlers:0,preschoolers:1,schoolAge:0,missedHours:4,hourly:22,insurance:'Private',deductible:1500,coinsurance:20,cap:7000},
 {cancer:'LUNG',age:72,size:2,location:'greenville_demo',income:0,otherIncome:29000,expenses:2000,infants:0,toddlers:0,preschoolers:0,schoolAge:0,missedHours:0,hourly:0,insurance:'Medicare',deductible:500,coinsurance:20,cap:9000},
 {cancer:'LYMPHOMA',age:20,size:1,location:'charlotte_demo',income:0,otherIncome:0,expenses:900,infants:0,toddlers:0,preschoolers:0,schoolAge:0,missedHours:0,hourly:0,insurance:'Uninsured',deductible:0,coinsurance:100,cap:0},
 {cancer:'PROSTATE',age:60,size:2,location:'raleigh_demo',income:220000,otherIncome:0,expenses:5000,infants:0,toddlers:0,preschoolers:0,schoolAge:0,missedHours:3,hourly:65,insurance:'Private',deductible:2000,coinsurance:20,cap:8000}
];
const DATA={cancer_type:[],regimen:[],hospital:[],county:[]};
const details=new Map();
const norm=s=>String(s??'').trim().toLowerCase();
let HOSPITAL_IDS=[];
let current=null, resolvedAddress=null, profileVersion=0, regimenVersion=0, detailVersion=0;
let realPricingByHospital = {};
let realPricingErrorsByHospital = {};
let realPricingOptions = [];
function setBusy(busy,message='Calculating treatment costs…'){
 $('load').disabled=busy;$('compareButton').disabled=busy;
 $('requestStatus').hidden=!busy;$('requestStatus').textContent=message;
 $('profile').setAttribute('aria-busy',String(busy));
}
function showRequestError(error){showFormErrors(error.errors?.length?error.errors:[error.message||String(error)]);}
async function fetchDetail(id){
 if(!details.has(id))details.set(id,await requestAPI('/api/regimen-detail',{query:{regimen:id}}));
 return details.get(id);
}
async function updateRegimen(){
 const version=++regimenVersion,cancer=$('cancer').value;
 ++detailVersion;
 $('regimen').innerHTML=placeholder();$('subtype').innerHTML=placeholder();$('regimenInfo').innerHTML='';
 $('regimen').disabled=true;
 if(!cancer)return;
 try {
  const [regimens,subtypes]=await Promise.all([
   requestAPI('/api/regimens',{query:{cancer}}),requestAPI('/api/assistance-subtypes',{query:{cancer}})
  ]);
  if(version!==regimenVersion)return;
  for(const r of regimens){const index=DATA.regimen.findIndex(x=>x.regimen_id===r.regimen_id);const row={...r,name:r.regimen};if(index<0)DATA.regimen.push(row);else DATA.regimen[index]=row;}
  $('regimen').innerHTML=placeholder()+regimens.map(r=>option(r.regimen_id,r.regimen)).join('');
  $('subtype').innerHTML=placeholder()+subtypes.map(value=>option(value,value)).join('');
 } finally { if(version===regimenVersion)$('regimen').disabled=false; }
}
async function regimenInfo(){
 const version=++detailVersion,id=$('regimen').value;
 $('regimenInfo').innerHTML='';
 if(!id)return;
 const detail=await fetchDetail(id);
 if(version!==detailVersion||id!==$('regimen').value)return;
 $('regimenInfo').innerHTML=`<p>
<strong>${detail.total_visits} visits · ${detail.total_weeks} weeks</strong>
<br>${link(detail.source_url,'Seeded regimen reference')}</p>
<details class="debug">
<summary>Phases before estimating</summary>${phaseTable(id)}</details>`;
}
function phaseTable(id){return `<div class="tablewrap">
<table>
<thead>
<tr>
<th>Phase / treatment</th>
<th>Start week</th>
<th>Cycles × visits</th>
<th>Cycle days</th>
</tr>
</thead>
<tbody>${(details.get(id)?.phases||[]).map(r=>`<tr>
<td>${r.phase}. ${esc(r.treatment)}</td>
<td>${r.start_week}</td>
<td>${r.cycles} × ${r.visits_per_cycle}</td>
<td>${r.cycle_days}</td>
</tr>`).join('')}</tbody>
</table>
</div>`;}
async function setLocation(){
 const selected=$('location').value;
 if(!selected){resolvedAddress=null;$('address').value='';$('state').value='';$('county').value='';HOSPITAL_IDS.forEach(h=>$('distance_'+h).value='');return;}
 const row=await requestAPI('/api/addresses/'+encodeURIComponent(selected));
 if($('location').value!==selected) return; // Ignore a stale asynchronous lookup.
 resolvedAddress=row;
 $('address').value=row.street_address+', '+row.city+', '+row.state;
 $('county').value=row.county;$('state').value=row.state;
 HOSPITAL_IDS.forEach(h=>$('distance_'+h).value=row.distances_miles[h]);
}
async function loadCase(){
 if($('scenario').value===''){showFormErrors(['Please select a test household first.']);return;}
 setBusy(true,'Loading the sample household…');
 $('stale').hidden=!current;
 const version=++profileVersion;
 try {
  const p=CASES[+$('scenario').value];
  for(const key of fields)if(key in p)$(key).value=p[key];
  $('subtype').value='';$('location').value=p.location;
  await updateRegimen();if(version!==profileVersion)return;
  $('regimen').value=DATA.regimen.find(r=>r.cancer_id===p.cancer).regimen_id;
  await Promise.all([regimenInfo(),setLocation()]);if(version!==profileVersion)return;
  updateConditionalFields();clearFilters();await run();
 } catch(error){if(version===profileVersion)showRequestError(error);}
 finally {setBusy(false);}
}
function showFormErrors(errors){$('errors').hidden=!errors.length;$('errors').className='error';$('errors').innerHTML='<strong>Check the profile:</strong><ul>'+errors.map(e=>`<li>${esc(e)}</li>`).join('')+'</ul>';}
function updateConditionalFields(){
 const uninsured=$('insurance').value==='Uninsured';
 for(const id of ['deductible','coinsurance','cap']){$(id).required=!uninsured;$(id).disabled=uninsured;}
 const lostPay=Number($('missedHours').value)>0;
 $('hourlyPayField').hidden=!lostPay;
 $('hourly').required=lostPay;$('hourly').disabled=!lostPay;
 for(const el of document.querySelectorAll('#profile input,#profile select')){
  const label=document.querySelector(`label[for="${el.id}"]`);if(label)label.classList.toggle('required-label',el.required&&!el.disabled);
 }
}
function readProfile(){const p=Object.fromEntries(fields.map(k=>[k,numeric.includes(k)?($(k).value.trim()===''?NaN:Number($(k).value)):$(k).value]));p.distances=HOSPITAL_IDS.map(h=>$('distance_'+h).value.trim()===''?NaN:Number($('distance_'+h).value));if(!(p.missedHours>0))p.hourly=0;p.childrenByAge={INFANT:p.infants,TODDLER:p.toddlers,PRESCHOOL:p.preschoolers,SCHOOL_AGE:p.schoolAge};p.children=p.infants+p.toddlers+p.preschoolers+p.schoolAge;p.addressId=resolvedAddress?.address_id;p.city=resolvedAddress?.city;p.distanceSource=resolvedAddress?.source;p.distanceOverrides=HOSPITAL_IDS.some((h,i)=>p.distances[i]!==resolvedAddress?.distances_miles[h]);return p;}
async function run(){
 const version=profileVersion;
 setBusy(true);showFormErrors([]);
 try {
  if(resolvedAddress?.address_id!==$('location').value) await setLocation();
  if(version!==profileVersion)return;
  const result = await requestAPI('/api/compare', {body: readProfile()});
  await fetchDetail(result.profile.regimen);

  const pricingResults = {};
const pricingErrors = {};

const supportedOptions = realPricingOptions.filter(
    option => option.regimen_id === result.profile.regimen
);

await Promise.all(supportedOptions.map(async option => {
    try {
        pricingResults[option.hospital_id] = await requestAPI(
            '/api/real-pricing',
            {
                query: {
                    regimen: option.regimen_id,
                    hospital: option.hospital_id,
                    payer: option.payer_name,
                    plan: option.plan_name
                }
            }
        );
    } catch (error) {
        pricingErrors[option.hospital_id] = error.message;
    }
}));

if (version !== profileVersion) return;

realPricingByHospital = pricingResults;
realPricingErrorsByHospital = pricingErrors;

  if (version !== profileVersion) return;

  current = result;
  page = 1;
  $('searchOutput').hidden = false;
  $('stale').hidden = true;
 const f=result.finances;
 $('financial').innerHTML=`<div class="metrics">
<div class="metric">Annual gross income<strong>${esc(money(f.annual))}</strong>
</div>
<div class="metric">2026 poverty guideline<strong>${money(f.guideline)}</strong>
</div>
<div class="metric">Income / FPL<strong>${esc(f.fpl.toFixed(1)+'%')}</strong>
</div>
<div class="metric">Monthly gross income<strong>${esc(money(f.monthly))}</strong>
</div>
<div class="metric">Usual monthly expenses<strong>${esc(money(result.profile.expenses))}</strong>
</div>
<div class="metric">Monthly income left for treatment<strong>${esc(money(f.available))}</strong>
</div>
</div>
<p class="small">Earnings + benefits / other income, before taxes. Disposable income = max(0, monthly gross income − usual expenses). ${f.annual===0?'Zero income: percentage burden is undefined; costs and funding gaps are still ranked.':''}</p>`;
 render();
 } catch(error){if(version===profileVersion){showRequestError(error);$('stale').hidden=!current;}}
 finally {setBusy(false);}
}
function aidCard(a){return `<div class="aid">
<strong>${esc(a.program_name)}</strong> <span class="badge warn">${esc(a.status)}</span>
<p>${esc(a.organization)} · ${esc(a.assistance_type)}<br>
<strong>Recorded benefit:</strong> ${esc(a.assistance_amount||'Not specified')}</p>
<p class="small">Income limit: ${a.income_limit_fpl==null?'not recorded':a.income_limit_fpl+'% FPL'} · age: ${a.min_age??'no min'}–${a.max_age??'no max'} · insurance: ${esc(a.accepted_insurance.join(', ')||'no restriction recorded')}</p>${a.reasons.length?'<p class="error">'+esc(a.reasons.join('; '))+'</p>':''}<p>${link(a.application_url,'Application / program page')} · ${link(a.source_url,'Seeded source')}</p>
<details class="debug">
<summary>All requirements</summary>${a.review.map(r=>`<p>${esc(r)}</p>`).join('')}
</details>
</div>`;}
function render(){
 if(!current)return;
 const aidText=norm($('aidType').value);
 const hasAid=a=>!aidText||norm(a.assistance_type).includes(aidText);
 let rows=current.results.filter(r=>(!$('hospitalFilter').value||r.hospital_id===$('hospitalFilter').value)&&($('maxDistance').value===''||r.distance<=Number($('maxDistance').value))&&($('maxCost').value===''||r.total<=Number($('maxCost').value))&&($('eligibility').value!=='eligible'||r.eligible));
 if($('sort').value&&$('sort').value!=='recommended') rows.sort((a,b)=>$('sort').value==='medical'?a.costs.medical-b.costs.medical:a[$('sort').value]-b[$('sort').value]);
 const count=rows.length,pages=Math.max(1,Math.ceil(count/PAGE_SIZE));page=Math.min(Math.max(page,1),pages);
 const navigation=()=>`<nav class="pagination" aria-label="Results pages">
<button type="button" data-page="1" ${page===1?'disabled':''}>First</button>
<button type="button" data-page="${page-1}" ${page===1?'disabled':''}>Previous</button>
<span>Page ${page} of ${pages} · ${count} results</span>
<button type="button" data-page="${page+1}" ${page===pages?'disabled':''}>Next</button>
<button type="button" data-page="${pages}" ${page===pages?'disabled':''}>Last</button>
</nav>`;
 const best=Math.min(...rows.map(x=>x.total));
 const shown=rows.slice((page-1)*PAGE_SIZE,page*PAGE_SIZE).map(x=>x.hospital_id);
 const compareTable=rows.length?`<section><h2>Compare all ${rows.length} hospitals</h2><p class="small">Click a hospital to see its full breakdown.</p><div class="tablewrap"><table class="compare"><thead><tr><th>Hospital</th><th class="right">Miles</th><th class="right">Medical</th><th class="right">Non-medical</th><th class="right">Total course cost</th><th class="right">Gap after income</th></tr></thead><tbody>${rows.map((x,n)=>`<tr data-goto="${Math.floor(n/PAGE_SIZE)+1}" class="${shown.includes(x.hospital_id)?'current':''} ${x.total===best?'best':''}"><td>${esc(x.name)}</td><td class="right">${esc(x.distance)}</td><td class="right">${money(x.costs.medical)}</td><td class="right">${money(x.total-x.costs.medical)}</td><td class="right"><strong>${money(x.total)}</strong></td><td class="right">${money(x.gap)}</td></tr>`).join('')}</tbody></table></div></section>`:'';
 $('results').innerHTML=compareTable+`<h2>Hospital details</h2>${rows.length?'':'<section>No hospital programs meet these filters. Clear filters or revise the profile.</section>'}`+navigation()+rows.slice((page-1)*PAGE_SIZE,page*PAGE_SIZE).map((r,i)=>{
 const aid=r.assistance.filter(a=>!a.reasons.length&&hasAid(a)), excluded=r.assistance.filter(a=>a.reasons.length&&hasAid(a));
 const labels={medical:'Medical out of pocket',travel:'Round-trip transportation',lodging:'Overnight lodging',meals:'Meals during overnight stays',childcare:'Childcare',lostWages:'Lost wages'};
 const regimen=DATA.regimen.find(x=>x.regimen_id===current.profile.regimen);
 const realPricing = realPricingByHospital[r.hospital_id];

 const realPricingError = realPricingErrorsByHospital[r.hospital_id];

 const supportsRealPricing = realPricingOptions.some(
     option =>
         option.hospital_id === r.hospital_id &&
         option.regimen_id === current.profile.regimen
 );
 return `<article>
<span class="badge">Rank #${current.results.indexOf(r)+1} of ${current.results.length}</span>
<span class="badge ${r.eligible?'':'warn'}">${esc(r.eligible?'Passes sample rules':'Does not pass sample rules')}</span>
<h2>${esc(r.name)}</h2>
<p>${esc(r.city)}, NC · ${esc(r.county)} County · ${esc(r.distance)} miles one way</p>
<p>
<strong>${esc(regimen.name)}</strong>
<br>${r.summary.visits} visits over ${r.summary.weeks} weeks (~${r.months.toFixed(1)} months). <span class="prototype-note">${esc(r.eligibilityReason)}</span>
</p>

<div class="metrics">
<div class="metric">Total course burden<strong>${esc(money(r.total))}</strong>
<small>Course range: ${esc(money(r.totalMin))}–${esc(money(r.totalMax))}</small>
</div>
<div class="metric">Gap after available income<strong>${esc(money(r.gap))}</strong>
</div>
<div class="metric">Cost / course gross income<strong>${esc(r.burden===null?'N/A':r.burden.toFixed(1)+'%')}</strong>
</div>
</div>
<div class="tablewrap">
<table>
<thead>
<tr>
<th>Course cost item</th>
<th class="right">Estimate</th>
</tr>
</thead>
<tbody>${Object.entries(r.costs).map(([k,v])=>`<tr>
<td>${labels[k]}</td>
<td class="right">${money(v)}</td>
</tr>`).join('')}<tr>
<th>Total (before assistance)</th>
<th class="right">${esc(money(r.total))}</th>
</tr>
</tbody>
</table>
</div>
<p>Medical OOP range: ${esc(money(r.medicalMin))}–${esc(money(r.medicalMax))}. <span class="prototype-note">Ranking and filters use midpoint estimates.</span>
</p>
<p>Course gross income: ${esc(money(r.courseIncome))} · Available course income: ${esc(money(r.budget))} · Average monthly burden: ${esc(money(r.monthly))}.</p>
<details class="debug">
<summary>How this estimate is calculated (formulas, rates & phases)</summary>
<p>Fictional full-course baseline: <strong>${esc(money(r.baseline))}</strong>, the midpoint of ${esc(money(r.price.standard_charge_min))}–${esc(money(r.price.standard_charge_max))}. Source table: ${esc(r.price.source_table)}; package ID: ${esc(r.price.treatment_id)}; type: ${esc(r.price.treatment_type)}. All amounts are USD per full course.</p>
<p>${esc(r.med.assumption)} Deductible component: ${esc(money(r.med.deductible))}; coinsurance before cap: ${esc(money(r.med.coinsurance))}. Insured estimate = min(remaining cap, deductible + remaining baseline × coinsurance).</p>
<p>Travel: ${r.summary.visits} × 2 × ${esc(r.distance)} × ${r.mileage.cents_per_mile}¢. Overnight stays: ${esc(r.nights)}; nightly lodging ${money(r.lodging.lodging)} + meals ${money(r.lodging.meals)} (${r.lodging.county==='STANDARD'?'state fallback':'county rate'}). Childcare (${esc(r.care.county)}, ${r.care.study_year}${r.care.county==='STANDARD'?', median fallback':''}): ${r.care.by_age.length?r.care.by_age.map(c=>`${esc(AGE_LABELS[c.age_group])} × ${c.children}: ${money(c.weekly_price)} weekly / 5 × ${r.summary.visits} = ${money(c.cost)}`).join('; '):'none'}.</p>
<p>Lost wages: ${r.summary.visits} × ${esc(current.profile.missedHours)} hours × ${esc(money(current.profile.hourly))}. Income period: ${r.summary.weeks}/52 of annual income; monthly expenses use the same period.</p>${phaseTable(current.profile.regimen)}</details>
${supportsRealPricing ? `
<details class="real-pricing-section">
<summary>Published hospital prices${realPricing&&realPricing.combined_minimum!=null?': '+money(realPricing.combined_minimum)+' (reference plan, before insurance)':''}</summary>

${realPricing ? `
<p>
Source: ${esc(realPricing.source)}.
Selected reference insurance plan:
${esc(realPricing.payer_name)} — ${esc(realPricing.plan_name)}.
This reference plan is not necessarily the patient's insurance plan.
The estimates use a representative patient weighing 70 kg and measuring
170 cm tall, with representative drug dosing and billing assumptions.
</p>

${realPricing.combined_minimum != null ? `
<div class="metrics">
    <div class="metric">
        Published-price subtotal minimum
        <strong>${money(realPricing.combined_minimum)}</strong>
    </div>

    <div class="metric">
        Published-price subtotal maximum
        <strong>${money(realPricing.combined_maximum)}</strong>
    </div>
</div>
` : ''}

${realPricing.contains_imputed_pricing ? `
<p class="small">
    ${realPricing.imputed_drug_components.map(drug => `
        ${esc(drug.drug_name)} pricing was estimated using the median
        normalized price across ${esc(drug.num_source_hospitals)}
        other hospitals because usable pricing was unavailable
        at the selected hospital.
    `).join(' ')}
</p>

<div class="metrics">
    <div class="metric">
        Supplemented subtotal minimum
        <strong>${money(realPricing.supplemented_combined_minimum)}</strong>
    </div>

    <div class="metric">
        Supplemented subtotal maximum
        <strong>${money(realPricing.supplemented_combined_maximum)}</strong>
    </div>

    <div class="metric">
        Imputed drug costs
        <strong>${money(realPricing.imputed_drug_cost)}</strong>
    </div>
</div>
` : ''}

<h4>Cost Breakdown</h4>

<div class="metrics">
    <div class="metric">
        Procedure subtotal minimum
        <strong>${money(realPricing.partial_minimum)}</strong>
    </div>

    <div class="metric">
        Procedure subtotal maximum
        <strong>${money(realPricing.partial_maximum)}</strong>
    </div>

    ${realPricing.drug_costs?.partial_illustrative_drug_cost != null ? `
    <div class="metric">
        Published-price drug subtotal
        <strong>${money(realPricing.drug_costs.partial_illustrative_drug_cost)}</strong>
    </div>
    ` : ''}

    ${realPricing.contains_imputed_pricing ? `
    <div class="metric">
        Supplemented drug subtotal
        <strong>${money(realPricing.supplemented_drug_subtotal)}</strong>
    </div>
    ` : ''}
</div>

<p class="small">
The combined figures are illustrative partial estimates, not verified
complete treatment costs or patient out-of-pocket expenses.
${esc(realPricing.drug_costs?.pricing_assumption || 'Drug pricing assumptions are unavailable')}.
Drug quantities are rounded up to whole assumed pricing units for each
administration, without vial sharing or dose adjustments.
Procedure costs include only components with suggested quantities and
may include overlapping administration encounters. Additional services
and unresolved billing quantities are excluded.
Reference insurance plans and pricing assumptions may differ between hospitals.
</p>

${realPricing.drug_costs && realPricing.drug_costs.drugs.length > 0 ? `
<details style="margin-top: 16px;">
    <summary style="font-size: 1.1rem; font-weight: 700; cursor: pointer;">
        View Individual Drug Costs
    </summary>

    <div style="padding: 12px 0;">
        ${realPricing.drug_costs.drugs.map(drug => {
            const isBillingUnit = drug.pricing_model === 'billing_unit';

            const unitLabel = isBillingUnit
                ? 'billing unit'
                : 'package';

            const quantityLabel = isBillingUnit
                ? 'billing units'
                : 'packages';

            return `
                <div style="padding: 10px 0; border-bottom: 1px solid #ddd;">
                    <strong>${esc(drug.drug_name)}</strong>

                    <p>Billing code: ${esc(drug.billing_code || drug.code)}</p>

                    ${drug.billing_code && drug.billing_code !== drug.code ? `
                        <p>Original treatment mapping: ${esc(drug.code)}</p>
                    ` : ''}

                    <p>Hospital pricing record: ${esc(drug.record_id)}</p>

                    <p>Published description: ${esc(drug.description)}</p>

                    <p>Assumed ${unitLabel} size: ${esc(drug.unit_mg)} mg</p>

                    <p>Pricing methodology: ${esc(drug.pricing_methodology)}</p>

                    <p>Illustrative ${quantityLabel}: ${esc(drug.quantity)}</p>

                    <p>Negotiated price per assumed ${unitLabel}: ${money(drug.unit_price)}</p>

                    <p>
                        Illustrative drug cost:
                        <strong>${money(drug.illustrative_cost)}</strong>
                    </p>
                </div>
            `;
        }).join('')}
    </div>
</details>
` : ''}
<details style="margin-top: 16px;">
    <summary style="font-size: 1.1rem; font-weight: 700; cursor: pointer;">
        View Individual Billing Codes and Negotiated Prices
    </summary>

    <div style="padding: 12px 0;">
        ${realPricing.phases.map(phase => `
            <div style="margin-bottom: 20px;">
                <h4 style="font-size: 1.1rem; font-weight: 700;">
                    Phase ${esc(phase.phase_no)}: ${esc(phase.treatment_name)}
                </h4>

                <p>Scheduled visits: ${esc(phase.scheduled_visits)}</p>

                ${(phase.components || []).map(component => `
                    <div style="padding: 10px 0; border-bottom: 1px solid #ddd;">
                        <strong>${esc(component.component_name || component.code)}</strong>

                        <p>
                            Billing code: ${esc(component.billing_code || component.code)}
                            (${esc(component.code_type)})
                        </p>

                        ${component.billing_code && component.billing_code !== component.code ? `
                            <p>Original treatment mapping: ${esc(component.code)}</p>
                        ` : ''}

                        ${component.pricing_basis === 'alternative_procedure_scenario' ? `
                            <p>Pricing basis: Revised 2026 radiation delivery code</p>
                        ` : ''}

                        ${component.pricing_basis === 'legacy_procedure_proxy' ? `
                            <p>Pricing basis: Legacy radiation delivery code</p>
                        ` : ''}

                        ${component.pricing_limitations ? `
                            <p class="small">${esc(component.pricing_limitations)}</p>
                        ` : ''}
                        <p>
                            Billing frequency: ${esc(component.billing_frequency)}
                        </p>

                        <p>
                            Suggested quantity:
                            ${component.billing_frequency === 'dose_dependent'
                                ? 'Calculated separately in individual drug costs'
                                : component.billing_frequency === 'conditional'
                                    ? 'Not routinely included'
                                    : component.suggested_quantity == null
                                        ? 'Requires verification'
                                        : esc(component.suggested_quantity)}
                        </p>

                        <p>
                            Negotiated price range:
                            ${component.minimum_price == null
                                ? 'Unavailable'
                                : money(component.minimum_price)}
                            –
                            ${component.maximum_price == null
                                ? 'Unavailable'
                                : money(component.maximum_price)}
                        </p>

                        <p>
                            Illustrative component cost:
                            ${component.billing_frequency === 'dose_dependent'
                                ? 'See drug cost estimates'
                                : component.cost_status === 'conditional_not_included'
                                    ? 'Not included in subtotal'
                                    : component.minimum_cost == null
                                        ? 'Unable to estimate'
                                        : money(component.minimum_cost) + ' – ' + money(component.maximum_cost)}
                        </p>

                        ${component.conditional_reason ? `
                            <p class="small">${esc(component.conditional_reason)}</p>
                        ` : ''}
                    </div>
                `).join('')}
            </div>
        `).join('')}
    </div>
</details>

<p class="small">
These records are not verified patient out-of-pocket estimates.
Drug quantities and billing frequencies require additional validation.
</p>
` : `
<p>${esc(realPricingError || 'Published hospital pricing data is unavailable.')}</p>
`}

</details>
` : `
<p class="small">
    Published treatment pricing estimates are not yet available
    for this hospital and regimen.
</p>
`}

<h3 style="margin-top:18px">${aid.length} potential assistance matches${aidText?' after text filter':''}</h3>
<p class="small">Matched on diagnosis, age, insurance, income (FPL) and location. Please confirm details with each program.</p>${aid.length?aid.map(aidCard).join(''):'<p>No potential assistance matches for this profile and assistance filter. See exclusions below.</p>'}<details class="debug">
<summary>${excluded.length} programs not matched (see why)</summary>${excluded.map(aidCard).join('')}</details>
</article>`;
 }).join('')+navigation();
 for(const tr of $('results').querySelectorAll('[data-goto]'))tr.addEventListener('click',()=>{page=Number(tr.dataset.goto);render();$('results').querySelector('article')?.scrollIntoView({block:'start',behavior:'smooth'});});
 for(const button of $('results').querySelectorAll('[data-page]'))button.addEventListener('click',()=>{page=Number(button.dataset.page);render();$('results').scrollIntoView({block:'start'});});
}
function clearFilters(){for(const id of ['hospitalFilter','maxDistance','maxCost','aidType'])$(id).value='';$('eligibility').value='';$('sort').value='';page=1;render();}
async function initialize(){
 const [cancers, hospitals, counties, addresses, info, pricingOptions] = await Promise.all([
    requestAPI('/api/cancers'),
    requestAPI('/api/hospitals'),
    requestAPI('/api/nc-counties'),
    requestAPI('/api/addresses'),
    requestAPI('/api/prototype-info'),
    requestAPI('/api/real-pricing-options')
]);

realPricingOptions = pricingOptions;
 DATA.cancer_type=cancers;DATA.hospital=hospitals;DATA.county=counties;HOSPITAL_IDS=info.hospitalIds;
 $('cancer').innerHTML=placeholder()+cancers.map(c=>option(c.cancer_id,c.name)).join('');
 $('location').innerHTML=placeholder()+addresses.map(a=>option(a.address_id,a.street_address+', '+a.city+', '+a.state+' ('+a.county+' County)')).join('');
 $('county').innerHTML=placeholder()+counties.map(county=>option(county,county)).join('');
 $('hospitalFilter').innerHTML+=hospitals.map(h=>option(h.hospital_id,h.name)).join('');
 $('distances').innerHTML=HOSPITAL_IDS.map(h=>`<label for="distance_${h}">${esc(hospitals.find(x=>x.hospital_id===h).name)}</label>
<input class="debug" id="distance_${h}" type="number" min="0" max="2000" step="0.1" required>`).join('');
 $('provenance').textContent=JSON.stringify(info,null,2);
 $('cancer').addEventListener('change',()=>updateRegimen().catch(showRequestError));
 $('regimen').addEventListener('change',()=>regimenInfo().catch(showRequestError));
 $('location').addEventListener('change',()=>setLocation().catch(showRequestError));
 const profileChanged=()=>{profileVersion++;updateConditionalFields();$('stale').hidden=!current;};
 $('profile').addEventListener('input',profileChanged);$('profile').addEventListener('change',profileChanged);
 $('profile').addEventListener('submit',e=>{e.preventDefault();if(!$('compareButton').disabled)run();});
 $('load').addEventListener('click',loadCase);
 for(const id of ['hospitalFilter','maxDistance','maxCost','eligibility','sort','aidType'])$(id).addEventListener('input',()=>{page=1;render();});
 $('clearFilters').addEventListener('click',clearFilters);$('regimen').innerHTML=placeholder();
 for(const id of ['cancer','regimen','location','state','county','insurance'])$(id).required=true;
 updateConditionalFields();$('runtimeStatus').hidden=true;setBusy(false);
}
initialize().catch(showStartupError);
