options(warn=2)
dir.create("private/index",showWarnings=FALSE,recursive=TRUE)
load("private/source/spData/data/nc.sids.rda")
d <- nc.sids
stopifnot(nrow(d)==100L, !anyDuplicated(d$CNTY.ID))
write.csv(data.frame(id=d$CNTY.ID,name=rownames(d),d[c("BIR74","SID74","BIR79","SID79")]),"private/index/intake.csv",row.names=FALSE)
for (key in c("CR85","CC89")) {
    nb <- get(paste0("nc",key,".nb"))
    id <- as.integer(attr(nb,"region.id"))
    stopifnot(length(id)==100,all(id==d$CNTY.ID))
    ed <- do.call(rbind,lapply(seq_along(nb),function(i){
       j <- nb[[i]]
       if(any(j>0)) cbind(from=id[i],to=id[j[j>0]])
    }))
    write.csv(ed,paste0("private/index/",key,".csv"),row.names=FALSE)
}
cat("Crosswalk rows",nrow(d),"fields in source table",ncol(d),"\n")
