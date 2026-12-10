"""Synthetic view data only. No credentials, production records or external services."""
import json
from pathlib import Path

STAMP = '2026-12-10T00:00:00Z'
EMPTY = {'rows': [], 'items': [], 'nextCursor': None}
OFFICE = [{'day': i, 'open': '09:00' if i < 6 else None, 'close': '18:00' if i < 6 else None} for i in range(1, 8)]

def views():
    zero = {'count': 0, 'totalFils': 0}
    return {
      '/api/finance/salaries': {'rows': [], 'totals': {'paidFils':0,'outstandingFils':0}},
      '/api/finance/vat': {'quarter': {'label':'2026-Q4','from':'2026-10-01','to':'2026-12-31'}, 'quarters':[{'label':'2026-Q4','from':'2026-10-01','to':'2026-12-31'}], 'outputs':[], 'inputs':[], 'worksheet':{'standardRatedSupplies':{'netFils':0,'vatFils':0},'zeroRatedSupplies':0,'exemptSupplies':0,'outOfScope':0,'reverseChargeReceived':{'netFils':0,'vatFils':0},'standardRatedExpenses':{'netFils':0,'recoverableVatFils':0},'outputVatDueFils':0,'inputVatRecoverableFils':0,'netPayableFils':0},'vatOwedNowFils':0,'lock':{'locked':False},'lateEntries':[]},
      '/api/tasks': EMPTY, '/api/viewings': {'rows': [], 'items': [], 'viewings': []},
      '/api/assistant/actions': {'actions': [], 'nextCursor': None}, '/api/assistant/conversations': EMPTY,
      '/api/digest/latest': {'digest': None, 'dates': [], 'optOut': True},
      '/api/deals/agents': [],
      '/api/finance/client-funds': EMPTY,
      '/api/finance/billing-parties': {'parties': []},
      '/api/finance/bank-accounts': {'bankAccounts': []},
      '/api/bookings/client-money/bank-accounts': {'bankAccounts': []},
      '/api/commission-payees': {'payees': [], 'rows': []},
      '/api/expenses': {'expenses': [], 'nextCursor': None}, '/api/expenses/approvals': EMPTY,
      '/api/finance/recurring': {'rows': [], 'items': [], 'rules': [], 'monthlyShareFils': 0},
      '/api/finance/statements': {'statements': [], 'rows': [], 'items': []},
      '/api/finance/money-movements': EMPTY,
      '/api/finance/cash': {'withdrawals': [], 'unlinked': [], 'totals': {k: 0 for k in ['remainingFils','withdrawnFils','receivedFils','spentFils','paidFils','depositedFils']}, 'ledgerBalanceFils': 0},
      '/api/finance/cash/balance': {'balanceFils': 0, 'ledgerBalanceFils': 0},
      '/api/finance/dashboard': {'cash': {'totalFils': 0, 'banks': [], 'cashInHandFils': 0}, 'clientFundsHeldFils': 0, 'vatThisQuarter': {'quarter': '2026-Q4', 'netFils': 0, 'netPayableFils': 0, 'outputVatFils': 0, 'inputVatFils': 0}, 'clientFunds': {'heldFils': 0, 'ledgerHeldFils': 0}, 'vat': {'quarter': '2026-Q4', 'netFils': 0, 'netPayableFils': 0, 'outputVatFils': 0, 'inputVatFils': 0}, 'overdueInvoices': zero, 'overdueClientInstalments': zero, 'unreconciledOver30Days': 0, 'expensesAwaitingApproval': 0, 'recurringDue': 0, 'einvoiceRejected': 0},
      '/api/settings/company': {'company': None, 'missing': ['legalName','trn','orn','address','phone']},
      '/api/finance/settings': {'settings': {'defaultTermsDays': 15, 'bankDetails': None, 'invoiceFooter': '', 'replyToEmail': '', 'einvoicingMode': 'off', 'remindersEnabled': False, 'reminderDaysBefore': 0, 'reminderOverdueDays': [3,7,14,30], 'updatedAt': STAMP}},
      '/api/leads-settings': {'settings': {'weights': {'load':45,'specialty':20,'language':15,'responsiveness':10,'fairness':10}, 'firstResponseMinutes':5,'warningMinutes':3,'highValueFils':1000000000,'stickinessDays':90,'fairnessCapMinutes':240,'requireValidBrn':True,'slaMinutes':5,'slaWarnMinutes':3,'requireBrn':True,'leadEmailSenders':['propertyfinder.ae','bayut.com'],'officeHours':OFFICE,'updatedAt':STAMP}},
      '/api/hr/settings/general': {'expiryAlertDays': [60,30,7,0], 'updatedAt': STAMP},
      '/api/hr/settings/leave-policy': {'policy': {'annualDays':30,'weekendDays':[6,7],'kinds':[]}, 'updatedAt':STAMP},
      '/api/hr/employee-options': {'items': [], 'employees': []},
      '/api/me/desk/leave': {'employee': None,'items': [],'balances': []},
      '/api/ai/settings': {'activeProvider': None,'encryptionReady':True,'gatewayReady':True,'providers':[{'id':p,'available':False,'keyState':'none','isActive':False,'model':'','autoFamilies':[]} for p in ['anthropic','openai','gemini','workers_ai']], 'features':[]},
      '/api/ai/usage': {'totals': {'calls':0,'failed':0,'inputTokens':0,'outputTokens':0,'costUsd':0}, 'byFeature':[],'byModel':[],'byDay':[]},
      '/api/system/jobs': {'items':[],'next':None}, '/api/system/errors': {'items':[],'next':None},
      '/api/system/health': {'jobs':[],'errors':{'unresolved24h':0,'unresolved7d':0},'ai':{'features':[]}},
      '/api/system/ops-settings': {'digestEnabled':False,'digestHour':8,'updatedAt':STAMP},
      '/api/bot/quick-replies': {'quickReplies':[]}, '/api/bot/templates': {'templates':[]},
      '/api/bot/settings': {'settings':{'mode':'off','autoHours':'always','maxBotTurns':12,'updatedAt':STAMP},'hours':OFFICE,'officeHours':OFFICE,'handoffRules':[],'readiness':{'draft':{'daysSoFar':0,'decided':0,'firstDraftAt':None,'uneditedPerMille':0,'reasons':[]},'ready':False,'eligible':False,'assistDays':0,'decided':0,'acceptedUnchanged':0,'totalDrafts':0,'requirements':[]},'companyOfficeHours':OFFICE},
      '/api/hr/holidays': {'items':[]},
    }

def get(path):
    if path.startswith('/api/assistant/conversations/') and path.endswith('/messages'):
        return {'messages': [], 'actions': [], 'nextCursor': None}
    if path.startswith('/api/finance/reconcile/') and path.endswith('/lines'):
        return {'rows': [], 'items': [], 'lines': [], 'nextCursor': None}
    return views().get(path)
