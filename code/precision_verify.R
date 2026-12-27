# Independent calculations for the post-review supplement only.
options(warn=2, digits=16)
read_result <- function(key)read.csv(paste0("results/",key,".csv"),stringsAsFactors=FALSE)
d <- read_result("precision")
src <- read_result("areas")
ed <- subset(read_result("edges"), graph=="CR85")
primary <- read_result("local")
stopifnot(nrow(ed)==246, nrow(d)==200, all(d$fips==src$fips), all(d$period==src$period),
          all(d$fips==primary$fips),all(d$period==primary$period),all(d$name==src$name))
ledger <- list()
test <- function(id,a,b,tol=1e-10){
  stopifnot(length(a)==length(b),all(is.finite(a)),all(is.finite(b)))
  gap <- max(abs(as.numeric(a)-as.numeric(b)))
  if(gap>tol)stop(paste(id,gap,tol))
  ledger[[id]] <<- data.frame(test=id,n=length(a),max_error=gap,tolerance=tol)
}
for(j in 1:2){
  ix <- ((j-1)*100+1):(j*100)
  x <- src[ix,]
  expected <- x$births*sum(x$deaths)/sum(x$births)
  u <- (x$deaths-expected)/sqrt(expected)
  u <- u-mean(u)
  lag <- sapply(x$fips,function(i){
    neighbors <- c(ed$b[ed$a==i],ed$a[ed$b==i])
    mean(u[match(neighbors,x$fips)])
  })
  test(paste0("local_I_",j),d$local_I[ix],u*lag/mean(u^2))
}
binary <- function(file,n){
  con <- file(paste0("private/precision/",file,".bin"),"rb")
  on.exit(close(con))
  a <- readBin(con,"integer",n=n+1,size=4,endian="little")
  stopifnot(length(a)==n)
  a
}
b <- array(binary("batch_counts",400000),c(100,2,1000,2))
stopifnot(all(b>=0),all(b<=10000),all(b[,1,,]+b[,2,,]>=10000))
recent <- matrix(aperm(apply(b,c(1,2,4),sum),c(1,3,2)),nrow=200)
before <- matrix(aperm(array(binary("original_counts",400),c(100,2,2)),c(1,3,2)),nrow=200)
for (label in c("original","new")){
  n <- if(label=="original")19999 else 10000000
  hits <- if(label=="original")before else recent
  key <- function(k)paste0(label,"_",k)
  field <- function(k)d[[key(k)]]
  ok <- function(k,estimate,tol=1e-10)test(key(k),estimate,field(k),tol)
  ok("B",rep(n,200),0)
  ok("lower_hits",hits[,1],0)
  ok("upper_hits",hits[,2],0)
  ok("ties",rowSums(hits)-n,0)
  ok("lower_mcse",sqrt(hits[,1]*(n-hits[,1])/n^3))
  ok("upper_mcse",sqrt(hits[,2]*(n-hits[,2])/n^3))
  raw <- pmin(1,2*(apply(hits,1,min)+1)/(n+1))
  ok("p",raw)
  ok("holm",p.adjust(raw,method="holm"))
  if(label=="original"){
    test("prespecified_p",raw,primary$p)
    test("prespecified_holm",p.adjust(raw,method="holm"),primary$holm)
  }
  # The exact binomial limits are monotone in the hit count for a common n.
  h <- apply(hits,1,min)
  for (denom in c(2,400)){
    a <- .05/denom/2
    lo <- pmin(1,2*ifelse(h==0,0,qbeta(a,pmax(1,h),n-h+1)))
    hi <- pmin(1,2*ifelse(h==n,1,qbeta(1-a,h+1,pmax(1,n-h))))
    if(denom==2){
      ok("p_lo",lo)
      ok("p_hi",hi)
    }else{
      ok("holm_lo",p.adjust(lo,method="holm"))
      ok("holm_hi",p.adjust(hi,method="holm"))
    }
  }
}
out <- do.call(rbind,ledger)
write.csv(out,"results/precision_validation.csv",row.names=FALSE)
cat("PASS",nrow(out),"groups",sum(out$n),"values, maximum discrepancy",max(out$max_error),"\n")

