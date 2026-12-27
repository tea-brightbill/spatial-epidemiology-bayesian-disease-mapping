# Independent calculations from spData, geographic ID crosswalk and retained log rates.
options(warn=2,digits=15)
load('private/source/spData/data/nc.sids.rda')
res <- function(x) read.csv(paste0('results/',x,'.csv'),stringsAsFactors=FALSE)
d <- res('design')
ix <- match(tolower(gsub(' ','',d$name)),tolower(gsub(' ','',rownames(nc.sids))))
stopifnot(!anyNA(ix),length(unique(ix))==100)
src <- nc.sids[ix,]
x <- src$BIR74/1000
y <- src$SID74
v <- src$BIR79/1000
z <- src$SID79
err <- list()
check <- function(key,a,b,tol=1e-9){
    stopifnot(length(a)==length(b),!anyNA(a),!anyNA(b),identical(is.finite(as.numeric(a)),is.finite(as.numeric(b))))
    dif <- abs(as.numeric(a)-as.numeric(b))
    dif[is.infinite(a)&a==b] <- 0
    m <- max(dif)
    if (!is.finite(m)||m>tol) stop(paste(key,m,tol))
    err[[key]] <<- data.frame(test=key,n=length(a),max_error=m,tolerance=tol)
}
ar <- res('areas')
check('four_source_fields',c(x,y,v,z),c(d$births/1000,d$deaths,d$future_births/1000,tail(ar$deaths,100)))
W <- list()
ed <- res('edges')
for (g in unique(ed$graph)){
    a <- matrix(0,100,100)
    rows <- ed[ed$graph==g,]
    a[cbind(match(rows$a,d$fips),match(rows$b,d$fips))] <- 1
    a <- a+t(a)
    if(g %in% c('CC89','CR85')){
        adj <- get(paste0('nc',g,'.nb'))
        mat <- matrix(0,100,100)
        for(i in 1:100) mat[i,adj[[i]]] <- 1
        check(paste0(g,'_adjacency'),a,mat[ix,ix])
    }
    sub <- which(rowSums(a)>0)
    Q <- (diag(rowSums(a))-a)[sub,sub]
    # For these four graphs exactly one nonsingleton component.
    pinv <- solve(Q+1/length(sub))-1/length(sub)
    geo <- exp(mean(log(diag(pinv))))
    dd <- rep(1,100)
    dd[sub] <- diag(pinv)/geo
    sf <- res('scaling')
    check(paste0(g,'_structure'),dd,sf$variance[sf$graph==g])
    W[[g]] <- a/pmax(1,rowSums(a))
}
for (j in 1:2){
    b <- list(x,v)[[j]]
    r <- list(y,z)[[j]]
    e <- sum(r)*b/sum(b)
    obs <- ar[ar$period==unique(ar$period)[j],]
    pr <- (r-e)/sqrt(e)
    check(paste0('period',j),c(r/b,e,r/e,pr),c(obs$rate,obs$expected,obs$smr,obs$pearson))
    for (g in names(W)){
        w <- W[[g]]
        lisa <- function(vals){
            u <- vals-mean(vals)
            as.vector(u*(w%*%u)/mean(u^2))
        }
        G <- res('global');G <- G[G$graph==g,]
        check(paste(g,j,'Moran'),c(sum(lisa(pr)),sum(lisa(r/b)))/sum(w),c(G$pearson[j],G$raw[j]))
        if(g=='CR85'){
            ll <- res('local')
            check(paste('local',j),lisa(pr),ll$local_I[ll$period==obs$period[1]])
        }
    }
}
check('Holm',p.adjust(ll$p,'holm'),ll$holm)
fc <- res('forecasts');ps <- res('performance');co <- res('county_scores')
po <- res('posterior')
base <- sum(y)/sum(x)
mle <- optimize(function(s){k <- exp(s); -sum(dnbinom(y,size=k,mu=base*x,log=TRUE))},c(-8,14),tol=1e-9)
k <- exp(mle$minimum)
check('eb_shape',k,res('eb')$prior_shape[1],1e-5)
lmat <- list()
for(j in seq_len(nrow(ps))){
    key <- ps$model[j]
    pp <- fc[fc$model==key,]
    ss <- co[co$model==key,]
    stopifnot(all(pp$fips==d$fips),all(ss$fips==d$fips))
    if (key %in% c('Pooled','Crude')){
        rate <- if(key=='Pooled')rep(base,100) else y/x
        logm <- dpois(z,rate*v,log=TRUE)
        qu <- sapply(c(.05,.95),function(p)qpois(p,rate*v))
    }else if (key %in% c('Jeffreys','EB')){
        shape <- if(key=='EB') y+k else y+.5
        den <- if(key=='EB') x+k/base else x
        rate <- shape/den
        logm <- dnbinom(z,size=shape,mu=rate*v,log=TRUE)
        qu <- sapply(c(.05,.95),function(p)qnbinom(p,size=shape,mu=rate*v))
    }else{
        con <- file(paste0('private/index/',key,'.bin'),'rb')
        A <- exp(matrix(readBin(con,'double',n=1200000,endian='little'),nrow=100))
        close(con)
        stopifnot(ncol(A)==12000)
        rate <- rowMeans(A)
        rr <- po[po$model==key,]
        check(paste(key,'posterior'),c(apply(A,1,quantile,c(.05,.5,.95)),rowMeans(A>base)),c(rbind(rr$q05,rr$median,rr$q95),rr$p_above))
        mu <- A*v
        logm <- log(rowMeans(matrix(dpois(z,mu),nrow=100)))
        qu <- cbind(pp$lo,pp$hi)
        for(t in 1:2){
            q <- qu[,t];p <- c(.05,.95)[t]
            cdf <- function(h)rowMeans(matrix(ppois(h,mu),nrow=100))
            stopifnot(all(cdf(q-1)<p),all(cdf(q)>=p))
        }
    }
    lmat[[key]] <- logm
    check(paste(key,'intervals'),c(qu),c(pp$lo,pp$hi))
    check(paste(key,'score'),c(rate,logm),c(pp$rate,ss$log_mass),1e-5)
    e <- rate-z/v
    alloc <- rate*v/sum(rate*v)
    metrics <- c(mean(logm),mean(abs(e)),sqrt(mean(e^2)),mean(e),weighted.mean(abs(e),v),sum(rate*v),mean(z>=qu[,1]&z<=qu[,2]),mean(qu[,2]-qu[,1]),mean(abs((alloc*sum(z)-z)/v)),sum(z[z>0]*log((alloc*sum(v)/v)[z>0]))/sum(z))
    check(paste(key,'metrics'),metrics,as.numeric(unlist(ps[j,-1])),1e-5)
}
check('paired',lmat$BYM2-lmat$IID,res('contrast')$contrast)
out <- do.call(rbind,err)
write.csv(out,'results/R_validation.csv',row.names=FALSE)
cat('PASS',nrow(out),'groups,',sum(out$n),'numbers. Maximum error',max(out$max_error),'\n')
cat('Spearman',cor(y/x,z/v,method='spearman'),'paired contrast',mean(lmat$BYM2-lmat$IID),'\n')
