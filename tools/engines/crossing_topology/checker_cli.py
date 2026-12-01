import argparse as cli_argparse
import hashlib as cli_hashlib
import pathlib as cli_pathlib
import sys as cli_sys


def cli_pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('duplicate JSON key: '+key)
        result[key]=value
    return result


def cli_no_float(text):
    raise ValueError('floating-point/NaN/Infinity value forbidden in exact certificate: '+text)


def cli_load(path):
    return bv_json.loads(path.read_text(),parse_float=cli_no_float,parse_constant=cli_no_float,object_pairs_hook=cli_pairs)


def cli_manifest(path):
    manifest=cli_load(path);base=path.resolve().parent
    bv_need(manifest['schema']=='q63.freeze.v1' and manifest['files'],'invalid freeze manifest')
    for relative,expected in manifest['files'].items():
        p=base/relative
        bv_need(p.resolve().is_relative_to(base),'manifest path escapes package')
        bv_need(p.is_file() and cli_hashlib.sha256(p.read_bytes()).hexdigest()==expected,'hash mismatch: '+relative)
    return {'status':'MANIFEST_VERIFIED','files':len(manifest['files']),'manifest_sha256':cli_hashlib.sha256(path.read_bytes()).hexdigest()}


def cli_main():
    parser=cli_argparse.ArgumentParser(description='Q63 exact independent replay checker; standard library only')
    parser.add_argument('certificate',nargs='?',type=cli_pathlib.Path,default=cli_pathlib.Path(__file__).with_name('reports')/'training.json')
    parser.add_argument('--manifest',type=cli_pathlib.Path)
    parser.add_argument('--output',type=cli_pathlib.Path)
    args=parser.parse_args()
    try:
        manifest=cli_manifest(args.manifest) if args.manifest else None
        c=cli_load(args.certificate)
        if c.get('schema')=='q63.bundle.v1':result=verify_bundle(c)
        elif c.get('kind')=='graph':result={'status':'VERIFIED','graph':verify_graph(c)}
        elif c.get('kind')=='incidence':result={'status':'VERIFIED','incidence':verify_incidence(c)}
        elif c.get('schema')=='q63-braid-v1':result={'status':'VERIFIED','braids':verify_braid(c)}
        else:raise ValueError('unsupported certificate kind or UNKNOWN search result')
        if manifest:result['manifest']=manifest
        result['isolated_mode']=bool(cli_sys.flags.isolated)
        parent=cli_pathlib.Path(__file__).resolve().parent
        sibling_imports=[]
        for name,module in cli_sys.modules.items():
            location=getattr(module,'__file__',None)
            if name!='__main__' and location and cli_pathlib.Path(location).resolve().parent==parent:
                sibling_imports.append(name)
        bv_need(not sibling_imports,'checker imported a sibling module')
        result['sibling_imports']=sibling_imports
        text=bv_json.dumps(result,indent=2,sort_keys=True)+'\n'
        if args.output:
            args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(text)
        print(text,end='')
        return 0
    except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError,OverflowError,RecursionError) as error:
        print(bv_json.dumps({'status':'REJECTED','error':str(error)}),file=cli_sys.stderr)
        return 1


if __name__=='__main__':raise SystemExit(cli_main())
