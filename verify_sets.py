import fitz, os, re, sys
SUBJ=[("assamese-mil","Assamese (MIL)","01"),("english","English","C1"),("general-mathematics","General Mathematics","C2"),("general-science","General Science","C3"),("social-science","Social Science","C4")]
def pixhash(page,dpi=40):
    p=page.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY)
    return p.samples
for folder,name,code in SUBJ:
    path="sets/%s-full-set.pdf"%folder
    doc=fitz.open(path)
    years=sorted([int(f[:-4]) for f in os.listdir(folder) if re.fullmatch(r"\d{4}\.pdf",f)],reverse=True)
    exp=1+sum(1+fitz.open(os.path.join(folder,"%d.pdf"%y)).page_count for y in years)
    print("==",path,"pages",doc.page_count,"expected",exp,"size %.1f MB"%(os.path.getsize(path)/1e6))
    assert doc.page_count==exp, "PAGE COUNT MISMATCH"
    # contents page text
    ct=doc[0].get_text()
    ok_contents = "HSLC previous-year question papers" in ct and name in ct and all(str(y) in ct for y in years)
    print("  contents page ok:",ok_contents, "| first rows:", " / ".join([l for l in ct.split("\n") if l.strip()][:6]))
    idx=1
    bad=[]
    for i,y in enumerate(years,1):
        sep=doc[idx].get_text()
        want="HSLC %d"%y
        if want not in sep or name not in sep:
            bad.append((y,"separator text",sep[:80]))
        # compare following page to source page 1
        src=fitz.open(os.path.join(folder,"%d.pdf"%y))
        a=pixhash(doc[idx+1]); b=pixhash(src[0])
        diff = 0 if a==b else sum(abs(x-y2) for x,y2 in zip(a,b))/max(1,len(a))
        if diff>3: bad.append((y,"page mismatch after separator",round(diff,2)))
        idx += 1+src.page_count
        src.close()
    print("  separators/papers ok:", not bad, bad[:5])
