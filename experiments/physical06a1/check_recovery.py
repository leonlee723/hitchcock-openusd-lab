"""Check both independent restorations against the matching measured environments."""
from compare import *
def restored(lab):
    result={}
    for variant,base in [('UPDATE','SOURCE_CUSTOM'),('ROLLBACK','SOURCE_PRISTINE')]:
        job=lab/'jobs'/variant
        ref=lab/'jobs'/base
        variant_expected=base if variant=='ROLLBACK' else variant
        for d,case in [('cpu','gs1'),('cuda','gs4')]:
            receipt(job/('restore-'+d),variant_expected,d)
            receipt(job/('solve-'+d),variant_expected,d)
            verify=load(job/('solve-'+d)/'verified.json')
            old=load(ref/case/'verified.json')
            check(verify['probe']==old['probe']==[480] and verify['marker']==old['marker'] and
                (verify['sha256']==old['sha256'])==(variant=='ROLLBACK') and verify['native']!=old['native'],'IDENTITY')
            bench=load(job/('restore-'+d)/'bench.json')
            expected=load(ref/(d+'-0')/'bench.json')
            digests=[r['digest'] for r in bench['raw']]
            check(digests==[r['digest'] for r in expected['raw']],'KERNEL')
            delta=pair(inspect_run(job/('solve-'+d)),inspect_run(ref/case))
            result[variant+'-'+d]=dict(build=verify['build'],native=verify['sha256'],
                probe=verify['probe'],marker=verify['marker'],vs_base=delta,digests=digests)
    save(lab/'recover-comparison.json',result)
if __name__=='__main__':restored(Path(sys.argv[1]))
