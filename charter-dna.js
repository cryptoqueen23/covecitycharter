'use strict';
(function(root){
function compareWords(before,after){
 const tokenize=s=>s.match(/\s+|[\p{L}\p{N}]+|[^\s\p{L}\p{N}]/gu)||[];
 const a=tokenize(before),b=tokenize(after),n=a.length,m=b.length;
 if((n+1)*(m+1)>4000000)throw new Error('Comparison too large; select a smaller section');
 const dp=Array.from({length:n+1},()=>new Uint32Array(m+1));
 for(let i=n-1;i>=0;i--)for(let j=m-1;j>=0;j--)dp[i][j]=a[i]===b[j]?1+dp[i+1][j+1]:Math.max(dp[i+1][j],dp[i][j+1]);
 const result=[];function add(kind,text){const last=result[result.length-1];if(last&&last.kind===kind)last.text+=text;else result.push({kind,text});}
 let i=0,j=0;
 while(i<n||j<m){if(i<n&&j<m&&a[i]===b[j]){add('same',a[i++]);j++;}else if(i<n&&(j===m||dp[i+1][j]>=dp[i][j+1]))add('removed',a[i++]);else add('added',b[j++]);}
 return result;
}
if(typeof module!=='undefined')module.exports={compareWords};else root.CharterDNA={compareWords};
})(typeof globalThis!=='undefined'?globalThis:this);
